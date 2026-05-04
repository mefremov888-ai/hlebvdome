"use client";
import { useEffect } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useAuthStore } from "@/lib/stores/auth";

const NAV = [
  { href: "/admin", label: "Обзор" },
  { href: "/admin/orders", label: "Заказы" },
  { href: "/admin/pages", label: "Страницы" },
  { href: "/admin/products", label: "Продукты" },
  { href: "/admin/leads", label: "Заявки" },
  { href: "/admin/content", label: "Контент" },
  { href: "/admin/campaigns", label: "Кампании" },
  { href: "/admin/seo", label: "SEO" },
  { href: "/admin/agents", label: "AI Агенты" },
  { href: "/admin/integrations", label: "Интеграции" },
  { href: "/admin/audit", label: "Аудит" },
];

export default function AdminLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { isAuthenticated, user, loading, checkAuth, logout } = useAuthStore();

  useEffect(() => { checkAuth(); }, [checkAuth]);

  if (pathname === "/admin/login") return <>{children}</>;

  if (loading) return (
    <div className="min-h-screen flex items-center justify-center bg-[#F6F3EF]">
      <p className="text-sm text-gray-400">Проверка авторизации...</p>
    </div>
  );

  if (!isAuthenticated) { router.push("/admin/login"); return null; }

  return (
    <div className="min-h-screen flex bg-[#F6F3EF]">
      <aside className="w-60 bg-[#1A1916] text-white/40 flex flex-col shrink-0">
        <div className="px-6 py-6 border-b border-white/5">
          <Link href="/admin" className="text-white font-display text-lg">Увинские кренделя</Link>
          <p className="text-[10px] tracking-[1.5px] uppercase text-white/20 mt-1">Панель управления</p>
        </div>
        <nav className="flex-1 px-3 py-4 space-y-0.5 overflow-y-auto">
          {NAV.map(item => {
            const active = pathname === item.href || (item.href !== "/admin" && pathname.startsWith(item.href));
            return (
              <Link key={item.href} href={item.href}
                className={`block px-4 py-2.5 text-[13px] font-medium transition-colors ${
                  active ? "bg-[#C8943E]/15 text-[#D4A854]" : "text-white/40 hover:text-white/70 hover:bg-white/5"
                }`}>
                {item.label}
              </Link>
            );
          })}
        </nav>
        <div className="px-4 py-3 border-t border-white/5 text-[11px] text-white/15">
          <a href={`${process.env.NEXT_PUBLIC_API_URL||"http://localhost:8000/api/v1"}/export/leads.csv`} className="block py-1 hover:text-white/40">Экспорт заявок CSV</a>
          <a href={`${process.env.NEXT_PUBLIC_API_URL||"http://localhost:8000/api/v1"}/export/orders.csv`} className="block py-1 hover:text-white/40">Экспорт заказов CSV</a>
        </div>
      </aside>
      <div className="flex-1 overflow-auto">
        <header className="bg-white border-b border-gray-100 px-8 py-4 flex items-center justify-between">
          <h1 className="text-sm font-semibold text-gray-900">Панель управления</h1>
          <div className="flex items-center gap-4">
            <span className="text-xs text-gray-400">{user?.name || user?.email}</span>
            <button onClick={() => { logout(); router.push("/admin/login"); }}
              className="text-xs text-gray-400 hover:text-red-600 transition-colors">Выйти</button>
          </div>
        </header>
        <main className="p-8">{children}</main>
      </div>
    </div>
  );
}
