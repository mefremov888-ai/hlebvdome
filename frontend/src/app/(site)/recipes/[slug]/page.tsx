import { type Metadata } from "next";
import { notFound } from "next/navigation";

const API = process.env.NEXT_PUBLIC_API_URL || "http://backend:8000/api/v1";

async function getRecipe(slug: string) {
  try {
    const res = await fetch(`${API}/content/recipes/public/${encodeURIComponent(slug)}`, { next: { revalidate: 300 } });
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
      body: JSON.stringify({ page_type: "recipe", slug }),
      next: { revalidate: 600 },
    });
    return res.ok ? await res.json() : null;
  } catch {
    return null;
  }
}

export async function generateMetadata({ params }: { params: { slug: string } }): Promise<Metadata> {
  const recipe = await getRecipe(params.slug);
  if (!recipe) return { title: "Рецепт не найден" };
  const seo = recipe.seo_meta || {};
  return {
    title: seo.title || `${recipe.title} — Увинские кренделя`,
    description: seo.description || recipe.description || undefined,
  };
}

const fmtMin = (n?: number | null) => (n ? `${n} мин` : "—");

export default async function RecipeDetailPage({ params }: { params: { slug: string } }) {
  const recipe = await getRecipe(params.slug);
  if (!recipe) notFound();
  const schemaData = await getSchema(params.slug);

  return (
    <>
      <header className="sticky top-0 z-50 bg-white/95 backdrop-blur-md border-b border-gray-100">
        <div className="max-w-7xl mx-auto px-6 md:px-12 h-20 flex items-center justify-between">
          <a href="/" className="flex items-center gap-3">
            <img src="/logo.png" alt="Увинские кренделя" className="h-12 w-auto" />
          </a>
          <nav className="hidden md:flex gap-8">
            {[["Каталог","/catalog"],["Рецепты","/recipes"],["Блог","/blog"],["О заводе","/about"]].map(([l,u]) => (
              <a key={u} href={u} className="text-xs font-semibold tracking-widest uppercase text-gray-500 hover:text-gray-900">{l}</a>
            ))}
          </nav>
        </div>
      </header>

      {/* Schema.org JSON-LD */}
      {schemaData?.schemas?.map((s: any, i: number) => (
        <script key={i} type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(s) }} />
      ))}

      <article className="max-w-4xl mx-auto px-6 md:px-12 py-12">
        <nav className="text-xs text-gray-400 font-light mb-6 flex gap-2">
          <a href="/" className="hover:text-gray-900">Главная</a> /
          <a href="/recipes" className="hover:text-gray-900">Рецепты</a> /
          <span className="text-gray-700">{recipe.title}</span>
        </nav>

        <h1 className="font-display text-4xl md:text-5xl mb-4">{recipe.title}</h1>
        {recipe.description && <p className="text-lg text-gray-500 font-light mb-8 max-w-3xl">{recipe.description}</p>}

        {recipe.featured_image_url && (
          <div className="aspect-[16/9] overflow-hidden bg-[#F6F3EF] mb-10">
            <img src={recipe.featured_image_url} alt={recipe.title} className="w-full h-full object-cover" />
          </div>
        )}

        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 bg-[#F6F3EF] p-6 mb-12 text-sm">
          <div><p className="text-[10px] uppercase tracking-widest text-gray-400 mb-1">Подготовка</p><p className="font-semibold">{fmtMin(recipe.prep_time_minutes)}</p></div>
          <div><p className="text-[10px] uppercase tracking-widest text-gray-400 mb-1">Готовка</p><p className="font-semibold">{fmtMin(recipe.cook_time_minutes)}</p></div>
          <div><p className="text-[10px] uppercase tracking-widest text-gray-400 mb-1">Сложность</p><p className="font-semibold">{recipe.difficulty === "easy" ? "Легко" : recipe.difficulty === "medium" ? "Средне" : "Сложно"}</p></div>
          <div><p className="text-[10px] uppercase tracking-widest text-gray-400 mb-1">Порций</p><p className="font-semibold">{recipe.servings || "—"}</p></div>
        </div>

        {recipe.ingredients?.length > 0 && (
          <section className="mb-12">
            <h2 className="font-display text-2xl mb-6">Ингредиенты</h2>
            <ul className="space-y-2 max-w-xl">
              {recipe.ingredients.map((ing: any, i: number) => (
                <li key={i} className="flex justify-between border-b border-gray-100 py-3 text-sm">
                  <span className="text-gray-700">{ing.name}</span>
                  <span className="text-gray-500 font-medium">{ing.amount} {ing.unit}</span>
                </li>
              ))}
            </ul>
          </section>
        )}

        {recipe.steps?.length > 0 && (
          <section className="mb-12">
            <h2 className="font-display text-2xl mb-6">Приготовление</h2>
            <ol className="space-y-6">
              {recipe.steps.map((st: any, i: number) => (
                <li key={i} className="flex gap-5">
                  <span className="shrink-0 w-10 h-10 rounded-full bg-[#C8943E] text-white flex items-center justify-center font-display text-lg">
                    {st.step ?? i + 1}
                  </span>
                  <p className="text-gray-700 leading-relaxed pt-2">{st.text}</p>
                </li>
              ))}
            </ol>
          </section>
        )}

        {recipe.tips && (
          <section className="mb-12 bg-[#F6F3EF] p-6 border-l-4 border-[#C8943E]">
            <h3 className="font-display text-xl mb-2">Совет от пекаря</h3>
            <p className="text-gray-700 text-sm leading-relaxed">{recipe.tips}</p>
          </section>
        )}

        {recipe.nutrition && Object.keys(recipe.nutrition).length > 0 && (
          <section className="mb-12">
            <h3 className="font-display text-xl mb-4">КБЖУ на порцию</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
              {recipe.nutrition.kcal && <div className="text-center bg-white border border-gray-100 p-4"><p className="text-2xl font-display">{recipe.nutrition.kcal}</p><p className="text-[10px] uppercase tracking-widest text-gray-400 mt-1">ккал</p></div>}
              {recipe.nutrition.protein && <div className="text-center bg-white border border-gray-100 p-4"><p className="text-2xl font-display">{recipe.nutrition.protein}г</p><p className="text-[10px] uppercase tracking-widest text-gray-400 mt-1">белки</p></div>}
              {recipe.nutrition.fat && <div className="text-center bg-white border border-gray-100 p-4"><p className="text-2xl font-display">{recipe.nutrition.fat}г</p><p className="text-[10px] uppercase tracking-widest text-gray-400 mt-1">жиры</p></div>}
              {recipe.nutrition.carbs && <div className="text-center bg-white border border-gray-100 p-4"><p className="text-2xl font-display">{recipe.nutrition.carbs}г</p><p className="text-[10px] uppercase tracking-widest text-gray-400 mt-1">углеводы</p></div>}
            </div>
          </section>
        )}
      </article>
    </>
  );
}
