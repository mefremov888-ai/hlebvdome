"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { contentApi } from "@/lib/api/client";

export default function ContentOverview() {
  const [stats, setStats] = useState({
    recipes: { published: 0, draft: 0 },
    blog: { published: 0, draft: 0 },
    seasonal: 0,
    faq: 0,
  });

  useEffect(() => {
    Promise.all([
      contentApi.recipes.list({ status: "published", limit: 1 }).catch(() => ({ total: 0 })),
      contentApi.recipes.list({ status: "draft", limit: 1 }).catch(() => ({ total: 0 })),
      contentApi.blog.list({ status: "published", limit: 1 }).catch(() => ({ total: 0 })),
      contentApi.blog.list({ status: "draft", limit: 1 }).catch(() => ({ total: 0 })),
      contentApi.seasonal.list().catch(() => ({ items: [] })),
      contentApi.faq.public().catch(() => ({ items: [] })),
    ]).then(([rp, rd, bp, bd, s, f]) => {
      setStats({
        recipes: { published: rp.total || 0, draft: rd.total || 0 },
        blog: { published: bp.total || 0, draft: bd.total || 0 },
        seasonal: (s.items || []).length,
        faq: (f.items || []).length,
      });
    });
  }, []);

  const cards = [
    {
      label: "Рецепты",
      href: "/admin/content/recipes",
      published: stats.recipes.published,
      draft: stats.recipes.draft,
      desc: "Домашние рецепты с КБЖУ и шагами",
    },
    {
      label: "Блог",
      href: "/admin/content/blog",
      published: stats.blog.published,
      draft: stats.blog.draft,
      desc: "Экспертные статьи о хлебопечении",
    },
    {
      label: "Сезонные страницы",
      href: "/admin/content/seasonal",
      published: stats.seasonal,
      draft: 0,
      desc: "Куличи, пряничный домик, масленица",
    },
    {
      label: "FAQ",
      href: "/admin/content/faq",
      published: stats.faq,
      draft: 0,
      desc: "Часто задаваемые вопросы",
    },
  ];

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h2 className="font-display text-2xl">Контент</h2>
        <Link
          href="/admin/agents"
          className="text-xs font-semibold tracking-widest uppercase border border-[#C8943E] text-[#C8943E] px-5 py-2.5 hover:bg-[#C8943E] hover:text-white transition-all"
        >
          AI-генерация
        </Link>
      </div>
      <p className="text-sm text-gray-500 font-light mb-8 max-w-2xl">
        Контент — это рецепты, статьи, сезонные страницы и FAQ. Каждый элемент имеет свой URL,
        Schema.org разметку и попадает в sitemap.xml после публикации.
      </p>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {cards.map((c) => (
          <Link
            key={c.href}
            href={c.href}
            className="bg-white border border-gray-100 p-6 hover:shadow-sm transition-shadow"
          >
            <div className="flex items-start justify-between mb-2">
              <h3 className="font-display text-xl">{c.label}</h3>
              <div className="text-right">
                <p className="font-display text-2xl text-[#C8943E]">{c.published}</p>
                <p className="text-[10px] uppercase tracking-widest text-gray-400">опубликовано</p>
              </div>
            </div>
            <p className="text-sm text-gray-500 font-light mb-3">{c.desc}</p>
            {c.draft > 0 && (
              <p className="text-xs text-gray-500">
                <span className="text-amber-600 font-semibold">{c.draft}</span> в черновиках
              </p>
            )}
          </Link>
        ))}
      </div>
    </div>
  );
}
