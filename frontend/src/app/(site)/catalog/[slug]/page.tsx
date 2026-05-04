import { notFound } from "next/navigation";
const API = process.env.NEXT_PUBLIC_API_URL || "http://backend:8000/api/v1";

async function getProduct(slug: string) {
  try { const r = await fetch(`${API}/products/catalog/${slug}`, { next: { revalidate: 60 } }); return r.ok ? r.json() : null; }
  catch { return null; }
}

export default async function ProductDetail({ params }: { params: { slug: string } }) {
  const product = await getProduct(params.slug);
  if (!product) notFound();
  const fmtPrice = (n: number) => new Intl.NumberFormat("ru-RU",{style:"currency",currency:"RUB",minimumFractionDigits:0}).format(n);
  const img = product.images?.[0];

  return (
    <>
      <header className="sticky top-0 z-50 bg-white/95 backdrop-blur-md border-b border-gray-100">
        <div className="max-w-7xl mx-auto px-6 md:px-12 h-20 flex items-center justify-between">
          <a href="/" className="flex items-center gap-3"><img src="/logo.png" alt="Logo" className="h-12 w-auto" /></a>
          <a href="/catalog" className="text-xs font-semibold tracking-widest uppercase text-gray-500 hover:text-gray-900">Назад в каталог</a>
        </div>
      </header>
      <div className="max-w-7xl mx-auto px-6 md:px-12 py-16">
        <nav className="text-sm text-gray-400 mb-8 font-light">
          <a href="/" className="hover:text-gray-600">Главная</a> <span className="mx-2">/</span>
          <a href="/catalog" className="hover:text-gray-600">Каталог</a> <span className="mx-2">/</span>
          <span className="text-gray-700">{product.name}</span>
        </nav>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-16">
          <div className="aspect-square bg-[#F6F3EF] flex items-center justify-center overflow-hidden">
            {img ? <img src={img.url} alt={product.name} className="w-full h-full object-cover" />
                 : <span className="text-gray-300 font-light">Фото</span>}
          </div>
          <div>
            <h1 className="font-display text-3xl md:text-4xl mb-4">{product.name}</h1>
            {product.short_description && <p className="text-gray-500 mb-6 font-light">{product.short_description}</p>}
            <div className="flex items-baseline gap-3 mb-8">
              <span className="text-3xl font-semibold">{fmtPrice(product.price)}</span>
              {product.old_price && <span className="text-lg text-gray-400 line-through">{fmtPrice(product.old_price)}</span>}
            </div>
            <div className="flex items-center gap-3 mb-8">
              <span className={`text-sm font-medium ${product.in_stock ? "text-green-700" : "text-red-600"}`}>
                {product.in_stock ? "В наличии" : "Нет в наличии"}
              </span>
            </div>
            {product.description && <div className="text-gray-600 leading-relaxed font-light mb-8 whitespace-pre-line">{product.description}</div>}
            <div className="flex gap-4">
              <a href="/contacts" className="flex-1 text-center py-4 bg-[#C8943E] text-white text-xs font-semibold tracking-[2px] uppercase hover:bg-[#D4A854] transition-all">
                Заказать
              </a>
              <a href="tel:+73413051234" className="px-8 py-4 border border-gray-200 text-gray-600 text-xs font-semibold tracking-[2px] uppercase hover:border-gray-900 hover:text-gray-900 transition-all">
                Позвонить
              </a>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
