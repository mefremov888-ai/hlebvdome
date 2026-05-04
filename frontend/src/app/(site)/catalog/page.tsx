import { type Metadata } from "next";

const API = process.env.NEXT_PUBLIC_API_URL || "http://backend:8000/api/v1";

export const metadata: Metadata = { title: "Каталог", description: "Каталог хлебобулочных и кондитерских изделий Увинского хлебозавода." };

async function getProducts(category?: string) {
  try {
    const qs = new URLSearchParams({ limit: "50" });
    if (category) qs.set("category", category);
    const res = await fetch(`${API}/products/catalog?${qs}`, { next: { revalidate: 60 } });
    return res.ok ? res.json() : { items: [], total: 0 };
  } catch { return { items: [], total: 0 }; }
}

async function getCategories() {
  try {
    const res = await fetch(`${API}/products/categories`, { next: { revalidate: 300 } });
    return res.ok ? res.json() : { items: [] };
  } catch { return { items: [] }; }
}

const fmtPrice = (n: number) => new Intl.NumberFormat("ru-RU", { style: "currency", currency: "RUB", minimumFractionDigits: 0 }).format(n);

export default async function CatalogPage({ searchParams }: { searchParams: { category?: string } }) {
  const [prodData, catData] = await Promise.all([getProducts(searchParams.category), getCategories()]);
  const products = prodData.items || [];
  const categories = catData.items || [];
  const active = searchParams.category;

  return (
    <>
      {/* Header */}
      <header className="sticky top-0 z-50 bg-white/95 backdrop-blur-md border-b border-gray-100">
        <div className="max-w-7xl mx-auto px-6 md:px-12 h-20 flex items-center justify-between">
          <a href="/" className="flex items-center gap-3">
            <img src="/logo.png" alt="Увинские кренделя" className="h-12 w-auto" />
          </a>
          <nav className="hidden md:flex gap-8">
            {[["Каталог","/catalog"],["О заводе","/about"],["Магазины","/contacts"],["Оптовикам","/wholesale"]].map(([l,u]) => (
              <a key={u} href={u} className="text-xs font-semibold tracking-widest uppercase text-gray-500 hover:text-gray-900 transition-colors">{l}</a>
            ))}
          </nav>
          <a href="/checkout" className="text-xs font-semibold tracking-widest uppercase border border-gray-200 px-5 py-2.5 text-gray-500 hover:text-gray-900 hover:border-gray-900 transition-all">
            Корзина
          </a>
        </div>
      </header>

      {/* Page title */}
      <div className="bg-[#F6F3EF] border-b border-[#E8E2DA]">
        <div className="max-w-7xl mx-auto px-6 md:px-12 py-14">
          <h1 className="font-display text-4xl md:text-5xl">Каталог <em className="italic text-[#C8943E]">продукции</em></h1>
          <p className="text-gray-500 mt-3 font-light">Более 80 видов хлебобулочных и кондитерских изделий</p>
        </div>
      </div>

      {/* Categories */}
      {categories.length > 0 && (
        <div className="border-b border-gray-100">
          <div className="max-w-7xl mx-auto px-6 md:px-12 py-4 flex gap-3 overflow-x-auto">
            <a href="/catalog" className={`shrink-0 px-5 py-2 text-sm font-medium transition-colors ${!active ? "bg-gray-900 text-white" : "bg-[#F6F3EF] text-gray-500 hover:text-gray-900"}`}>
              Все товары
            </a>
            {categories.map((c: any) => (
              <a key={c.id} href={`/catalog?category=${c.slug}`}
                className={`shrink-0 px-5 py-2 text-sm font-medium transition-colors ${active === c.slug ? "bg-gray-900 text-white" : "bg-[#F6F3EF] text-gray-500 hover:text-gray-900"}`}>
                {c.name}
              </a>
            ))}
          </div>
        </div>
      )}

      {/* Products */}
      <div className="max-w-7xl mx-auto px-6 md:px-12 py-12">
        {products.length === 0 ? (
          <div className="text-center py-24 text-gray-400">
            <p className="font-display text-2xl mb-2">Каталог пуст</p>
            <p className="text-sm font-light">Товары появятся после запуска бэкенда и загрузки seed данных</p>
          </div>
        ) : (
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
            {products.map((product: any) => (
              <a key={product.id} href={`/catalog/${product.slug}`}
                className="group cursor-pointer transition-transform duration-500 hover:-translate-y-1.5">
                <div className="aspect-square overflow-hidden bg-[#F6F3EF] mb-4 relative">
                  {product.images?.[0] ? (
                    <img src={product.images[0].url} alt={product.name}
                      className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105" />
                  ) : (
                    <div className="w-full h-full flex items-center justify-center text-gray-300 text-sm font-light">Фото</div>
                  )}
                  {product.is_featured && (
                    <div className="absolute top-3 left-3 px-3 py-1 bg-[#C8943E] text-white text-[10px] font-bold tracking-widest uppercase">Хит</div>
                  )}
                  {product.is_new && (
                    <div className="absolute top-3 left-3 px-3 py-1 bg-gray-900 text-white text-[10px] font-bold tracking-widest uppercase">Новинка</div>
                  )}
                </div>
                <p className="text-[10px] font-semibold tracking-[2px] uppercase text-gray-400 mb-1">
                  {categories.find((c: any) => c.id === product.category_id)?.name || ""}
                </p>
                <p className="font-display text-base font-medium leading-snug mb-1">{product.name}</p>
                {product.short_description && <p className="text-xs text-gray-400 mb-3 font-light">{product.short_description}</p>}
                <div className="flex items-center justify-between">
                  <span className="text-lg font-semibold">{fmtPrice(product.price)}</span>
                  <button className="w-9 h-9 border border-gray-200 flex items-center justify-center text-gray-500 hover:bg-gray-900 hover:text-white hover:border-gray-900 transition-all text-sm">
                    +
                  </button>
                </div>
              </a>
            ))}
          </div>
        )}
      </div>
    </>
  );
}
