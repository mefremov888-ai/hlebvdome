import { type Metadata } from "next";

const API = process.env.NEXT_PUBLIC_API_URL || "http://backend:8000/api/v1";

export const metadata: Metadata = {
  title: "Блог — Увинские кренделя",
  description: "Полезные статьи о хлебе, выпечке и истории Удмуртии от Увинского хлебозавода.",
};

async function getArticles() {
  try {
    const res = await fetch(`${API}/content/blog/public?limit=24`, { next: { revalidate: 300 } });
    return res.ok ? await res.json() : { items: [], total: 0 };
  } catch {
    return { items: [], total: 0 };
  }
}

const fmtDate = (s?: string | null) =>
  s ? new Date(s).toLocaleDateString("ru-RU", { day: "numeric", month: "long", year: "numeric" }) : "";

export default async function BlogPage() {
  const { items: articles = [] } = await getArticles();

  return (
    <>
      <header className="sticky top-0 z-50 bg-white/95 backdrop-blur-md border-b border-gray-100">
        <div className="max-w-7xl mx-auto px-6 md:px-12 h-20 flex items-center justify-between">
          <a href="/" className="flex items-center gap-3"><img src="/logo.png" alt="Увинские кренделя" className="h-12 w-auto" /></a>
          <nav className="hidden md:flex gap-8">
            {[["Каталог","/catalog"],["Рецепты","/recipes"],["Блог","/blog"],["О заводе","/about"],["Контакты","/contacts"]].map(([l,u]) => (
              <a key={u} href={u} className="text-xs font-semibold tracking-widest uppercase text-gray-500 hover:text-gray-900">{l}</a>
            ))}
          </nav>
          <a href="/checkout" className="text-xs font-semibold tracking-widest uppercase border border-gray-200 px-5 py-2.5 text-gray-500 hover:text-gray-900 hover:border-gray-900 transition-all">Корзина</a>
        </div>
      </header>

      <div className="bg-[#F6F3EF] border-b border-[#E8E2DA]">
        <div className="max-w-7xl mx-auto px-6 md:px-12 py-14">
          <h1 className="font-display text-4xl md:text-5xl">Журнал <em className="italic text-[#C8943E]">пекаря</em></h1>
          <p className="text-gray-500 mt-3 font-light max-w-2xl">
            60 лет опыта в каждой статье — о тонкостях хлебопечения, традициях Удмуртии и закулисье завода.
          </p>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-6 md:px-12 py-12">
        {articles.length === 0 ? (
          <div className="text-center py-24 text-gray-400">
            <p className="font-display text-2xl mb-2">Скоро здесь появятся статьи</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-10">
            {articles.map((a: any) => (
              <a key={a.id} href={`/blog/${a.slug}`} className="group block">
                <div className="aspect-[16/10] overflow-hidden bg-[#F6F3EF] mb-4">
                  {a.featured_image_url ? (
                    <img src={a.featured_image_url} alt={a.title} className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105" />
                  ) : (
                    <div className="w-full h-full flex items-center justify-center text-gray-300 text-sm font-light">Фото</div>
                  )}
                </div>
                <p className="text-[10px] font-semibold tracking-[2px] uppercase text-gray-400 mb-2">
                  {a.category && a.category !== "general" ? a.category : "Статья"} · {a.read_time_minutes || 5} мин чтения
                </p>
                <h3 className="font-display text-xl leading-snug mb-2 group-hover:text-[#C8943E] transition-colors">{a.title}</h3>
                {a.excerpt && <p className="text-sm text-gray-500 font-light line-clamp-3">{a.excerpt}</p>}
                <p className="text-xs text-gray-400 mt-4">{fmtDate(a.published_at || a.created_at)}</p>
              </a>
            ))}
          </div>
        )}
      </div>
    </>
  );
}
