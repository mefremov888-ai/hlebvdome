import { type Metadata } from "next";
import { notFound } from "next/navigation";

const API = process.env.NEXT_PUBLIC_API_URL || "http://backend:8000/api/v1";

async function getArticle(slug: string) {
  try {
    const res = await fetch(`${API}/content/blog/public/${encodeURIComponent(slug)}`, { next: { revalidate: 300 } });
    return res.ok ? await res.json() : null;
  } catch {
    return null;
  }
}

async function getSchema(slug: string) {
  try {
    const res = await fetch(`${API}/seo/schemas?request_url=${encodeURIComponent(process.env.NEXT_PUBLIC_SITE_URL || "https://uva-hleb.ru")}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ page_type: "article", slug }),
      next: { revalidate: 600 },
    });
    return res.ok ? await res.json() : null;
  } catch {
    return null;
  }
}

export async function generateMetadata({ params }: { params: { slug: string } }): Promise<Metadata> {
  const article = await getArticle(params.slug);
  if (!article) return { title: "Статья не найдена" };
  const seo = article.seo_meta || {};
  return {
    title: seo.title || `${article.title} — Увинские кренделя`,
    description: seo.description || article.excerpt || article.description || undefined,
  };
}

const fmtDate = (s?: string | null) =>
  s ? new Date(s).toLocaleDateString("ru-RU", { day: "numeric", month: "long", year: "numeric" }) : "";

// Bare-bones Markdown → HTML for the small subset we generate
function renderMarkdown(md: string): string {
  if (!md) return "";
  const lines = md.split(/\r?\n/);
  const out: string[] = [];
  let inList = false;
  for (const raw of lines) {
    const line = raw.trim();
    if (!line) { if (inList) { out.push("</ul>"); inList = false; } out.push(""); continue; }
    if (line.startsWith("### ")) { if (inList) { out.push("</ul>"); inList = false; } out.push(`<h3 class="font-display text-xl mt-8 mb-3">${line.slice(4)}</h3>`); continue; }
    if (line.startsWith("## ")) { if (inList) { out.push("</ul>"); inList = false; } out.push(`<h2 class="font-display text-2xl mt-10 mb-4">${line.slice(3)}</h2>`); continue; }
    if (line.startsWith("# ")) { if (inList) { out.push("</ul>"); inList = false; } out.push(`<h1 class="font-display text-3xl mt-10 mb-4">${line.slice(2)}</h1>`); continue; }
    if (/^[-*]\s/.test(line)) { if (!inList) { out.push("<ul class=\"list-disc pl-6 space-y-2 my-4\">"); inList = true; } out.push(`<li>${line.replace(/^[-*]\s/, "")}</li>`); continue; }
    if (inList) { out.push("</ul>"); inList = false; }
    out.push(`<p class="text-gray-700 leading-relaxed mb-5">${line}</p>`);
  }
  if (inList) out.push("</ul>");
  return out.join("\n");
}

export default async function BlogDetailPage({ params }: { params: { slug: string } }) {
  const article = await getArticle(params.slug);
  if (!article) notFound();
  const schemaData = await getSchema(params.slug);

  return (
    <>
      <header className="sticky top-0 z-50 bg-white/95 backdrop-blur-md border-b border-gray-100">
        <div className="max-w-7xl mx-auto px-6 md:px-12 h-20 flex items-center justify-between">
          <a href="/" className="flex items-center gap-3"><img src="/logo.png" alt="Увинские кренделя" className="h-12 w-auto" /></a>
          <nav className="hidden md:flex gap-8">
            {[["Каталог","/catalog"],["Рецепты","/recipes"],["Блог","/blog"],["О заводе","/about"]].map(([l,u]) => (
              <a key={u} href={u} className="text-xs font-semibold tracking-widest uppercase text-gray-500 hover:text-gray-900">{l}</a>
            ))}
          </nav>
        </div>
      </header>

      {schemaData?.schemas?.map((s: any, i: number) => (
        <script key={i} type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(s) }} />
      ))}

      <article className="max-w-3xl mx-auto px-6 md:px-12 py-12">
        <nav className="text-xs text-gray-400 font-light mb-6 flex gap-2">
          <a href="/" className="hover:text-gray-900">Главная</a> /
          <a href="/blog" className="hover:text-gray-900">Блог</a> /
          <span className="text-gray-700">{article.title}</span>
        </nav>

        <p className="text-[10px] font-semibold tracking-[2px] uppercase text-[#C8943E] mb-3">
          {article.category && article.category !== "general" ? article.category : "Статья"} · {article.read_time_minutes || 5} мин чтения
        </p>
        <h1 className="font-display text-4xl md:text-5xl mb-4 leading-tight">{article.title}</h1>
        {article.excerpt && <p className="text-lg text-gray-500 font-light mb-6">{article.excerpt}</p>}
        <p className="text-sm text-gray-400 mb-10">{fmtDate(article.published_at || article.created_at)}</p>

        {article.featured_image_url && (
          <div className="aspect-[16/9] overflow-hidden bg-[#F6F3EF] mb-10">
            <img src={article.featured_image_url} alt={article.title} className="w-full h-full object-cover" />
          </div>
        )}

        <div className="prose prose-lg max-w-none" dangerouslySetInnerHTML={{ __html: renderMarkdown(article.content || "") }} />

        {article.tags?.length > 0 && (
          <div className="mt-12 pt-8 border-t border-gray-100 flex flex-wrap gap-2">
            {article.tags.map((t: string) => (
              <span key={t} className="px-3 py-1 bg-[#F6F3EF] text-xs text-gray-600">{t}</span>
            ))}
          </div>
        )}
      </article>
    </>
  );
}
