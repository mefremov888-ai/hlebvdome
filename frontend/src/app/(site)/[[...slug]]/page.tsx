import { type Metadata } from "next";
import { notFound } from "next/navigation";
import SectionForm from "@/components/sections/SectionForm";

const API = process.env.NEXT_PUBLIC_API_URL || "http://backend:8000/api/v1";

const fmtPrice = (n: number) =>
  new Intl.NumberFormat("ru-RU", { style: "currency", currency: "RUB", minimumFractionDigits: 0 }).format(n);

async function getPage(slug: string) {
  try {
    const url = `${API}/public/render?slug=${encodeURIComponent(slug)}`;
    const res = await fetch(url, { next: { revalidate: 60 } });
    if (!res.ok) return null;
    return res.json();
  } catch { return null; }
}

async function getProducts(params: { source?: string; category?: string; max_items?: number }) {
  try {
    const qs = new URLSearchParams();
    qs.set("limit", String(Math.max(1, Math.min(48, params.max_items ?? 8))));
    if (params.source === "featured") qs.set("featured", "true");
    if (params.source === "new") qs.set("is_new", "true");
    if (params.category) qs.set("category", params.category);
    const res = await fetch(`${API}/products/catalog?${qs}`, { next: { revalidate: 60 } });
    if (!res.ok) return [];
    const data = await res.json();
    return data.items || [];
  } catch { return []; }
}

export async function generateMetadata({ params }: { params: { slug?: string[] } }): Promise<Metadata> {
  const slug = params.slug?.join("/") || "/";
  const page = await getPage(slug);
  if (!page) return { title: "Страница не найдена" };
  const seo = page.seo_meta || {};
  return {
    title: seo.title || page.title,
    description: seo.description || page.description,
    openGraph: { title: seo.og_title || seo.title || page.title, description: seo.og_description || seo.description },
  };
}

export default async function DynamicPage({ params }: { params: { slug?: string[] } }) {
  const slug = params.slug?.join("/") || "/";
  const page = await getPage(slug);
  if (!page) notFound();

  const sections = (page.sections || [])
    .filter((s: any) => s.visible !== false)
    .sort((a: any, b: any) => a.sort_order - b.sort_order);

  // Pre-fetch products for any product_grid sections so the page is fully server-rendered.
  const productGridFetches = await Promise.all(
    sections.map((s: any) =>
      s.type === "product_grid"
        ? getProducts({ source: s.props?.source, category: s.props?.category, max_items: s.props?.max_items })
        : Promise.resolve(null)
    )
  );

  return (
    <main>
      {sections.map((section: any, idx: number) => (
        <SectionBlock
          key={section.id}
          section={section}
          products={productGridFetches[idx] || undefined}
        />
      ))}
    </main>
  );
}

function SectionBlock({ section, products }: { section: any; products?: any[] }) {
  const p = section.props || {};

  switch (section.type) {
    case "header":
      return (
        <header className="sticky top-0 z-50 bg-white/95 backdrop-blur-md border-b border-gray-100">
          <div className="max-w-7xl mx-auto px-6 md:px-12 h-20 flex items-center justify-between">
            <a href="/" className="flex items-center gap-3">
              {p.logo_url && <img src={p.logo_url} alt="Logo" className="h-12 w-auto" />}
            </a>
            <nav className="hidden md:flex gap-8">
              {(p.nav_items || []).map((item: any, i: number) => (
                <a key={i} href={item.url} className="text-xs font-semibold tracking-widest uppercase text-gray-500 hover:text-gray-900 transition-colors">
                  {item.label}
                </a>
              ))}
            </nav>
            <div className="flex items-center gap-6">
              <a href="tel:+73413051234" className="hidden lg:block text-sm text-gray-500">+7 (34130) 5-12-34</a>
              <a href="/checkout" className="text-xs font-semibold tracking-widest uppercase text-gray-500 hover:text-gray-900 border border-gray-200 px-5 py-2.5 hover:border-gray-900 transition-all">
                Корзина
              </a>
            </div>
          </div>
        </header>
      );

    case "hero":
      return (
        <section className="relative min-h-[85vh] flex items-end bg-[#1A1916]">
          <div className="absolute inset-0 bg-gradient-to-b from-[#2A1F14] via-[#1A1916] to-[#0F0E0C]" />
          <div className="relative z-10 max-w-7xl mx-auto px-6 md:px-12 pb-24 pt-40">
            <p className="text-xs font-semibold tracking-[3px] uppercase text-[#C8943E] mb-7">
              Увинский хлебозавод · Основан в 1964
            </p>
            <h1 className="font-display text-4xl md:text-6xl lg:text-7xl font-normal text-white leading-[1.1] max-w-2xl mb-6">
              {p.headline || "Хлеб, который помнит вкус настоящего"}
            </h1>
            {p.subheadline && (
              <p className="text-base text-white/45 max-w-md leading-relaxed mb-10 font-light">
                {p.subheadline}
              </p>
            )}
            <div className="flex gap-4 flex-wrap">
              {p.button_text && (
                <a href={p.button_url || "/catalog"} className="px-10 py-4 bg-[#C8943E] text-white text-xs font-semibold tracking-[2px] uppercase hover:bg-[#D4A854] transition-all hover:-translate-y-0.5">
                  {p.button_text}
                </a>
              )}
              <a href="/about" className="px-10 py-4 border border-white/20 text-white/70 text-xs font-semibold tracking-[2px] uppercase hover:border-white/50 hover:text-white transition-all">
                Наша история
              </a>
            </div>
          </div>
        </section>
      );

    case "product_grid": {
      const items = products || [];
      const cols = p.columns === 3 ? "lg:grid-cols-3" : "lg:grid-cols-4";
      return (
        <section className="py-20 md:py-28">
          <div className="max-w-7xl mx-auto px-6 md:px-12">
            {p.headline && (
              <div className="flex items-end justify-between mb-14 pb-6 border-b border-gray-200">
                <h2 className="font-display text-3xl md:text-4xl">
                  {p.headline.split(" ").slice(0, -1).join(" ")}{" "}
                  <em className="italic text-[#C8943E]">{p.headline.split(" ").pop()}</em>
                </h2>
                <a href="/catalog" className="text-xs font-semibold tracking-widest uppercase text-[#C8943E]">
                  Весь каталог
                </a>
              </div>
            )}
            {items.length === 0 ? (
              <div className="text-center py-16 text-gray-400">
                <p className="text-sm font-light">Пока нет товаров для отображения</p>
                <a href="/catalog" className="text-[#C8943E] text-sm font-semibold mt-2 inline-block">Перейти в каталог</a>
              </div>
            ) : (
              <div className={`grid grid-cols-2 md:grid-cols-3 ${cols} gap-6`}>
                {items.map((product: any) => (
                  <a key={product.id} href={`/catalog/${product.slug}`}
                    className="group cursor-pointer transition-transform duration-500 hover:-translate-y-1.5">
                    <div className="aspect-square overflow-hidden bg-[#F6F3EF] mb-4 relative">
                      {product.images?.[0]?.url ? (
                        <img src={product.images[0].url} alt={product.name}
                          className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105" />
                      ) : (
                        <div className="w-full h-full flex items-center justify-center text-gray-300 text-sm font-light">Фото</div>
                      )}
                      {product.is_featured && (
                        <div className="absolute top-3 left-3 px-3 py-1 bg-[#C8943E] text-white text-[10px] font-bold tracking-widest uppercase">Хит</div>
                      )}
                      {product.is_new && !product.is_featured && (
                        <div className="absolute top-3 left-3 px-3 py-1 bg-gray-900 text-white text-[10px] font-bold tracking-widest uppercase">Новинка</div>
                      )}
                    </div>
                    <p className="font-display text-base font-medium leading-snug mb-1">{product.name}</p>
                    {product.short_description && <p className="text-xs text-gray-400 mb-3 font-light">{product.short_description}</p>}
                    <div className="flex items-center justify-between">
                      <span className="text-lg font-semibold">{fmtPrice(product.price)}</span>
                      <span className="w-9 h-9 border border-gray-200 flex items-center justify-center text-gray-500 group-hover:bg-gray-900 group-hover:text-white group-hover:border-gray-900 transition-all text-sm">+</span>
                    </div>
                  </a>
                ))}
              </div>
            )}
          </div>
        </section>
      );
    }

    case "image_block":
      return (
        <section className="py-20">
          <div className="max-w-7xl mx-auto px-6 md:px-12">
            {p.headline && <h2 className="font-display text-3xl md:text-4xl mb-8 text-center">{p.headline}</h2>}
            {Array.isArray(p.images) && p.images.length > 0 ? (
              <div className={`grid gap-4 ${p.images.length >= 4 ? "grid-cols-2 md:grid-cols-4" : "grid-cols-1 md:grid-cols-3"}`}>
                {p.images.map((img: any, i: number) => (
                  <div key={i} className="aspect-[4/3] overflow-hidden bg-[#F6F3EF]">
                    {img.url
                      ? <img src={img.url} alt={img.alt || ""} className="w-full h-full object-cover" />
                      : <div className="w-full h-full flex items-center justify-center text-gray-300 text-sm font-light">Фото</div>}
                  </div>
                ))}
              </div>
            ) : p.url ? (
              <img src={p.url} alt={p.alt || ""} className="w-full h-auto object-cover" />
            ) : null}
            {p.caption && <p className="mt-4 text-center text-xs text-gray-400 font-light tracking-wide">{p.caption}</p>}
          </div>
        </section>
      );

    case "testimonials":
      return (
        <section className="py-20 md:py-28 bg-[#F6F3EF]">
          <div className="max-w-7xl mx-auto px-6 md:px-12">
            {p.headline && (
              <h2 className="font-display text-3xl md:text-4xl mb-14 text-center">
                {p.headline.split(" ").slice(0, -1).join(" ")}{" "}
                <em className="italic text-[#C8943E]">{p.headline.split(" ").pop()}</em>
              </h2>
            )}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {(p.items || []).map((t: any, i: number) => (
                <figure key={i} className="bg-white p-8 border border-[#E8E2DA]">
                  <blockquote className="text-gray-600 leading-relaxed font-light italic mb-6">«{t.quote}»</blockquote>
                  <figcaption>
                    <p className="text-sm font-semibold text-gray-900">{t.author}</p>
                    {t.role && <p className="text-xs text-gray-400 font-light mt-1">{t.role}</p>}
                  </figcaption>
                </figure>
              ))}
            </div>
          </div>
        </section>
      );

    case "faq":
      return (
        <section className="py-20 md:py-28">
          <div className="max-w-3xl mx-auto px-6 md:px-12">
            {p.headline && <h2 className="font-display text-3xl md:text-4xl mb-12 text-center">{p.headline}</h2>}
            <div className="divide-y divide-gray-100 border-y border-gray-100">
              {(p.items || []).map((q: any, i: number) => (
                <details key={i} className="group py-6">
                  <summary className="flex justify-between items-start cursor-pointer list-none">
                    <span className="font-display text-lg pr-8">{q.question}</span>
                    <span className="text-[#C8943E] text-2xl leading-none transition-transform group-open:rotate-45">+</span>
                  </summary>
                  <p className="mt-4 text-gray-500 leading-relaxed font-light">{q.answer}</p>
                </details>
              ))}
            </div>
          </div>
        </section>
      );

    case "form":
      return (
        <SectionForm
          headline={p.headline}
          description={p.description}
          fields={p.fields}
          buttonText={p.button_text}
          formSlug={p.form_slug || "contact"}
          source={p.source || "homepage"}
        />
      );

    case "cta":
      return (
        <section className="py-20 bg-[#0F0E0C]">
          <div className="max-w-2xl mx-auto px-6 text-center">
            <p className="text-xs font-semibold tracking-[3px] uppercase text-[#C8943E] mb-6">Сотрудничество</p>
            <h2 className="font-display text-3xl md:text-4xl text-white mb-4">
              {p.headline || "Поставки для бизнеса"}
            </h2>
            {p.description && <p className="text-white/40 leading-relaxed mb-10 font-light">{p.description}</p>}
            <div className="flex gap-4 justify-center flex-wrap">
              <a href={p.button_url || "/contacts"} className="px-10 py-4 bg-[#C8943E] text-white text-xs font-semibold tracking-[2px] uppercase hover:bg-[#D4A854] transition-all">
                {p.button_text || "Связаться"}
              </a>
            </div>
          </div>
        </section>
      );

    case "text_block":
      return (
        <section className="py-20">
          <div className="max-w-3xl mx-auto px-6 md:px-12">
            {p.headline && <h2 className="font-display text-3xl md:text-4xl mb-8">{p.headline}</h2>}
            {p.content && <div className="text-gray-600 leading-relaxed font-light whitespace-pre-line">{p.content}</div>}
          </div>
        </section>
      );

    case "footer":
      return (
        <footer className="bg-[#1A1916] text-white/35 pt-16 pb-8">
          <div className="max-w-7xl mx-auto px-6 md:px-12">
            <div className="grid grid-cols-1 md:grid-cols-4 gap-12 mb-12">
              <div className="md:col-span-2">
                <p className="font-display text-xl text-white mb-3">Увинские кренделя</p>
                <p className="text-sm leading-relaxed font-light">
                  Завод хлебобулочных изделий. Свежая выпечка каждый день с 1964 года.
                  Увинский район, Удмуртская Республика.
                </p>
              </div>
              <div>
                <p className="text-[10px] tracking-[2px] uppercase text-white/20 font-semibold mb-5">Каталог</p>
                {["Хлеб","Выпечка","Печенье","Кексы","Пряники"].map(c => (
                  <a key={c} href="/catalog" className="block text-sm text-white/30 hover:text-[#D4A854] transition-colors mb-2 font-light">{c}</a>
                ))}
              </div>
              <div>
                <p className="text-[10px] tracking-[2px] uppercase text-white/20 font-semibold mb-5">Контакты</p>
                <a href={`tel:${p.phone}`} className="block text-sm text-[#C8943E] font-medium mb-2">{p.phone}</a>
                <a href={`mailto:${p.email}`} className="block text-sm text-white/30 hover:text-[#D4A854] mb-2 font-light">{p.email}</a>
                <p className="text-sm text-white/30 font-light">{p.address}</p>
              </div>
            </div>
            <div className="border-t border-white/5 pt-6 flex justify-between text-xs text-white/20 font-light">
              <span>&copy; {new Date().getFullYear()} {p.company_name}</span>
              <span>Удмуртская Республика</span>
            </div>
          </div>
        </footer>
      );

    default:
      return <div className="py-12 text-center text-gray-300 text-sm">Секция: {section.type}</div>;
  }
}
