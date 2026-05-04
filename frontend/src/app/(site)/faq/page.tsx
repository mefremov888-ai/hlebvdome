import { type Metadata } from "next";

const API = process.env.NEXT_PUBLIC_API_URL || "http://backend:8000/api/v1";

export const metadata: Metadata = {
  title: "Вопросы и ответы — Увинские кренделя",
  description: "Ответы на частые вопросы о продукции, доставке и корпоративных заказах Увинского хлебозавода.",
};

interface FaqItem {
  id: string;
  question: string;
  answer: string;
  category?: string;
}

async function getFaqs(): Promise<FaqItem[]> {
  try {
    const res = await fetch(`${API}/content/faq/public`, { next: { revalidate: 600 } });
    if (!res.ok) return [];
    const data = await res.json();
    return data.items || [];
  } catch {
    return [];
  }
}

const CATEGORY_LABELS: Record<string, string> = {
  company: "О заводе",
  delivery: "Доставка и магазины",
  products: "Продукция",
  business: "Опт и сотрудничество",
  general: "Прочее",
};

export default async function FaqPage() {
  const items = await getFaqs();

  // Group by category, preserve sort_order within group
  const grouped = items.reduce<Record<string, FaqItem[]>>((acc, item) => {
    const key = item.category || "general";
    (acc[key] = acc[key] || []).push(item);
    return acc;
  }, {});

  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    mainEntity: items.map((q) => ({
      "@type": "Question",
      name: q.question,
      acceptedAnswer: { "@type": "Answer", text: q.answer },
    })),
  };

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
      />

      <header className="sticky top-0 z-50 bg-white/95 backdrop-blur-md border-b border-gray-100">
        <div className="max-w-7xl mx-auto px-6 md:px-12 h-20 flex items-center justify-between">
          <a href="/" className="flex items-center gap-3"><img src="/logo.png" alt="Увинские кренделя" className="h-12 w-auto" /></a>
          <nav className="hidden md:flex gap-8">
            {[["Каталог","/catalog"],["Рецепты","/recipes"],["Блог","/blog"],["О заводе","/about"],["Контакты","/contacts"]].map(([l,u]) => (
              <a key={u} href={u} className="text-xs font-semibold tracking-widest uppercase text-gray-500 hover:text-gray-900">{l}</a>
            ))}
          </nav>
        </div>
      </header>

      <div className="bg-[#F6F3EF] border-b border-[#E8E2DA]">
        <div className="max-w-4xl mx-auto px-6 md:px-12 py-14">
          <h1 className="font-display text-4xl md:text-5xl">
            Вопросы и <em className="italic text-[#C8943E]">ответы</em>
          </h1>
          <p className="text-gray-500 mt-3 font-light max-w-2xl">
            Самое частое — про доставку, состав и корпоративные заказы. Если не нашли ответ — напишите нам.
          </p>
        </div>
      </div>

      <main className="max-w-4xl mx-auto px-6 md:px-12 py-14">
        {items.length === 0 ? (
          <p className="text-gray-400 text-sm py-12 text-center">
            Список вопросов появится в ближайшее время.
          </p>
        ) : (
          Object.entries(grouped).map(([category, questions]) => (
            <section key={category} className="mb-12">
              <p className="text-[10px] font-semibold tracking-[3px] uppercase text-[#C8943E] mb-5">
                {CATEGORY_LABELS[category] || category}
              </p>
              <div className="divide-y divide-gray-100 border-y border-gray-100">
                {questions.map((q) => (
                  <details key={q.id} className="group py-5 px-1">
                    <summary className="cursor-pointer flex items-start justify-between gap-4 list-none">
                      <h3 className="font-display text-lg leading-snug pr-4 group-hover:text-[#C8943E] transition-colors">
                        {q.question}
                      </h3>
                      <span className="text-[#C8943E] text-2xl font-light leading-none transition-transform group-open:rotate-45">+</span>
                    </summary>
                    <div className="mt-3 text-sm text-gray-600 font-light leading-relaxed">
                      {q.answer}
                    </div>
                  </details>
                ))}
              </div>
            </section>
          ))
        )}

        <div className="mt-16 text-center bg-[#F6F3EF] border border-[#E8E2DA] py-12 px-8">
          <p className="font-display text-2xl mb-2">Не нашли ответ?</p>
          <p className="text-gray-500 font-light mb-6">Напишите нам — отвечаем в течение рабочего дня.</p>
          <a
            href="/contacts"
            className="inline-block bg-[#1A1A1A] text-white px-8 py-3 text-xs font-bold uppercase tracking-widest hover:bg-[#C8943E] transition"
          >
            Связаться
          </a>
        </div>
      </main>
    </>
  );
}
