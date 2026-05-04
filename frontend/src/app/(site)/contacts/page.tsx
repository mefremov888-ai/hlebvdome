import { type Metadata } from "next";
import ContactForm from "./contact-form";

const API = process.env.NEXT_PUBLIC_API_URL || "http://backend:8000/api/v1";

export const metadata: Metadata = {
  title: "Контакты — Увинские кренделя",
  description: "Адреса магазинов, телефоны и форма обратной связи Увинского хлебозавода в Удмуртии.",
};

async function getLocations() {
  try {
    const res = await fetch(`${API}/orders/locations`, { next: { revalidate: 600 } });
    return res.ok ? await res.json() : { items: [] };
  } catch {
    return { items: [] };
  }
}

async function getSettings() {
  try {
    const res = await fetch(`${API}/settings/public`, { next: { revalidate: 600 } });
    return res.ok ? await res.json() : { settings: {} };
  } catch {
    return { settings: {} };
  }
}

// Settings are stored as JSONB and the API returns the raw value, which can be
// either a primitive ({"value": "..."} wrapper) or an i18n dict ({"ru": "..."}).
function unwrap(v: any, fallback: string): string {
  if (typeof v === "string") return v;
  if (v && typeof v === "object") return v.value ?? v.ru ?? v.en ?? fallback;
  return fallback;
}

export default async function ContactsPage() {
  const [locData, setData] = await Promise.all([getLocations(), getSettings()]);
  const locations = locData.items || [];
  const settings = setData.settings || {};

  const phone = unwrap(settings.contact_phone, "+7 (34130) 5-12-34");
  const email = unwrap(settings.contact_email, "info@uva-hleb.ru");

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
        </div>
      </header>

      <div className="bg-[#F6F3EF] border-b border-[#E8E2DA]">
        <div className="max-w-7xl mx-auto px-6 md:px-12 py-14">
          <h1 className="font-display text-4xl md:text-5xl">
            Свяжитесь с <em className="italic text-[#C8943E]">нами</em>
          </h1>
          <p className="text-gray-500 mt-3 font-light max-w-2xl">
            Завод и фирменные магазины в Уве. Звоните, пишите или приезжайте — будем рады.
          </p>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-6 md:px-12 py-12 grid grid-cols-1 lg:grid-cols-2 gap-12">
        {/* Contact info + locations */}
        <div>
          <div className="mb-10">
            <h2 className="font-display text-2xl mb-5">Связаться напрямую</h2>
            <div className="space-y-3">
              <div className="flex items-baseline gap-3">
                <span className="text-[10px] font-bold uppercase tracking-widest text-gray-400 w-20">Телефон</span>
                <a href={`tel:${phone.replace(/\D/g, "")}`} className="text-lg font-display hover:text-[#C8943E]">{phone}</a>
              </div>
              <div className="flex items-baseline gap-3">
                <span className="text-[10px] font-bold uppercase tracking-widest text-gray-400 w-20">Email</span>
                <a href={`mailto:${email}`} className="text-base hover:text-[#C8943E]">{email}</a>
              </div>
              <div className="flex items-baseline gap-3">
                <span className="text-[10px] font-bold uppercase tracking-widest text-gray-400 w-20">Адрес</span>
                <span className="text-sm text-gray-600">п. Ува, Удмуртская Республика</span>
              </div>
            </div>
          </div>

          {locations.length > 0 && (
            <div>
              <h2 className="font-display text-2xl mb-5">Фирменные магазины</h2>
              <div className="space-y-4">
                {locations.map((loc: any) => (
                  <div key={loc.id} className="bg-white border border-gray-100 p-5">
                    <p className="font-display text-lg mb-1">{loc.name}</p>
                    <p className="text-sm text-gray-500 mb-2">{loc.address}</p>
                    {loc.phone && <p className="text-xs text-gray-400">Тел: <a href={`tel:${loc.phone.replace(/\D/g, "")}`} className="hover:text-[#C8943E]">{loc.phone}</a></p>}
                    {loc.working_hours?.weekdays && (
                      <p className="text-xs text-gray-400 mt-1">Часы: {loc.working_hours.weekdays}</p>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Contact form */}
        <div>
          <ContactForm />
        </div>
      </div>
    </>
  );
}
