import { type Metadata } from "next";

const API = process.env.NEXT_PUBLIC_API_URL || "http://backend:8000/api/v1";

export const metadata: Metadata = {
  title: "Рецепты — Увинские кренделя",
  description: "Домашние рецепты выпечки от пекарей Увинского хлебозавода с 1964 года.",
};

async function getRecipes() {
  try {
    const res = await fetch(`${API}/content/recipes/public?limit=24`, { next: { revalidate: 300 } });
    return res.ok ? res.json() : { items: [], total: 0 };
  } catch {
    return { items: [], total: 0 };
  }
}

const minutes = (n?: number | null) => (n ? `${n} мин` : "—");

export default async function RecipesPage() {
  const { items: recipes = [] } = await getRecipes();

  return (
    <>
      <header className="sticky top-0 z-50 bg-white/95 backdrop-blur-md border-b border-gray-100">
        <div className="max-w-7xl mx-auto px-6 md:px-12 h-20 flex items-center justify-between">
          <a href="/" className="flex items-center gap-3">
            <img src="/logo.png" alt="Увинские кренделя" className="h-12 w-auto" />
          </a>
          <nav className="hidden md:flex gap-8">
            {[["Каталог","/catalog"],["Рецепты","/recipes"],["Блог","/blog"],["О заводе","/about"],["Контакты","/contacts"]].map(([l,u]) => (
              <a key={u} href={u} className="text-xs font-semibold tracking-widest uppercase text-gray-500 hover:text-gray-900 transition-colors">{l}</a>
            ))}
          </nav>
          <a href="/checkout" className="text-xs font-semibold tracking-widest uppercase border border-gray-200 px-5 py-2.5 text-gray-500 hover:text-gray-900 hover:border-gray-900 transition-all">Корзина</a>
        </div>
      </header>

      <div className="bg-[#F6F3EF] border-b border-[#E8E2DA]">
        <div className="max-w-7xl mx-auto px-6 md:px-12 py-14">
          <h1 className="font-display text-4xl md:text-5xl">
            Домашние <em className="italic text-[#C8943E]">рецепты</em>
          </h1>
          <p className="text-gray-500 mt-3 font-light max-w-2xl">
            Проверенные рецепты от пекарей с 60-летним опытом. Точные граммовки, тайминги и шаги.
          </p>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-6 md:px-12 py-12">
        {recipes.length === 0 ? (
          <div className="text-center py-24 text-gray-400">
            <p className="font-display text-2xl mb-2">Скоро здесь появятся рецепты</p>
            <p className="text-sm font-light">Сейчас наши пекари записывают семейные рецепты</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {recipes.map((r: any) => (
              <a key={r.id} href={`/recipes/${r.slug}`} className="group block transition-transform duration-500 hover:-translate-y-1">
                <div className="aspect-[4/3] overflow-hidden bg-[#F6F3EF] mb-4 relative">
                  {r.featured_image_url ? (
                    <img src={r.featured_image_url} alt={r.title} className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105" />
                  ) : (
                    <div className="w-full h-full flex items-center justify-center text-gray-300 text-sm font-light">Фото</div>
                  )}
                  <div className="absolute top-3 left-3 px-3 py-1 bg-white/90 text-gray-700 text-[10px] font-bold tracking-widest uppercase">
                    {r.difficulty === "easy" ? "Легко" : r.difficulty === "medium" ? "Средне" : "Сложно"}
                  </div>
                </div>
                <p className="text-[10px] font-semibold tracking-[2px] uppercase text-gray-400 mb-1">Рецепт</p>
                <h3 className="font-display text-xl leading-snug mb-2 group-hover:text-[#C8943E] transition-colors">{r.title}</h3>
                {r.description && <p className="text-sm text-gray-500 font-light mb-3 line-clamp-2">{r.description}</p>}
                <div className="flex gap-4 text-xs text-gray-400 pt-3 border-t border-gray-100">
                  <span>Подготовка: <strong className="text-gray-700">{minutes(r.prep_time_minutes)}</strong></span>
                  <span>Готовка: <strong className="text-gray-700">{minutes(r.cook_time_minutes)}</strong></span>
                  {r.servings && <span>Порций: <strong className="text-gray-700">{r.servings}</strong></span>}
                </div>
              </a>
            ))}
          </div>
        )}
      </div>
    </>
  );
}
