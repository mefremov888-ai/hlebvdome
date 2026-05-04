"use client";
import { useState } from "react";
import { leadsApi } from "@/lib/api/client";

type Field = { name: string; type?: string; label: string; required?: boolean; placeholder?: string };

type Props = {
  headline?: string;
  description?: string;
  fields?: Field[];
  buttonText?: string;
  formSlug?: string;
  source?: string;
};

const DEFAULT_FIELDS: Field[] = [
  { name: "name", type: "text", label: "Имя", required: true },
  { name: "phone", type: "tel", label: "Телефон", required: true },
  { name: "message", type: "textarea", label: "Сообщение" },
];

export default function SectionForm({
  headline,
  description,
  fields = DEFAULT_FIELDS,
  buttonText = "Отправить",
  formSlug = "contact",
  source = "homepage",
}: Props) {
  const [values, setValues] = useState<Record<string, string>>({});
  const [consent, setConsent] = useState(false);
  const [status, setStatus] = useState<"idle" | "sending" | "ok" | "error">("idle");
  const [error, setError] = useState<string | null>(null);

  const set = (k: string, v: string) => setValues((s) => ({ ...s, [k]: v }));

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!consent) {
      setError("Подтвердите согласие на обработку персональных данных");
      return;
    }
    setStatus("sending");
    setError(null);
    try {
      await leadsApi.submit({
        form_slug: formSlug,
        name: values.name,
        phone: values.phone,
        email: values.email,
        message: values.message,
        form_data: values,
        source,
        consent: true,
      });
      setStatus("ok");
      setValues({});
      setConsent(false);
    } catch (e: any) {
      setStatus("error");
      setError(e?.message || "Не удалось отправить. Попробуйте позже.");
    }
  };

  if (status === "ok") {
    return (
      <section className="py-20 md:py-28 bg-[#1A1916] text-white">
        <div className="max-w-2xl mx-auto px-6 md:px-12 text-center">
          <h2 className="font-display text-3xl md:text-4xl mb-4">Спасибо!</h2>
          <p className="text-white/50 font-light mb-8">Мы получили вашу заявку и свяжемся с вами в ближайшее время.</p>
          <button
            onClick={() => setStatus("idle")}
            className="text-xs font-semibold tracking-[2px] uppercase text-[#C8943E] hover:text-[#D4A854] transition-colors"
          >
            Отправить ещё одну заявку
          </button>
        </div>
      </section>
    );
  }

  return (
    <section className="py-20 md:py-28 bg-[#1A1916] text-white">
      <div className="max-w-2xl mx-auto px-6 md:px-12">
        {headline && (
          <h2 className="font-display text-3xl md:text-4xl mb-4 text-center">{headline}</h2>
        )}
        {description && (
          <p className="text-white/40 mb-10 text-center font-light leading-relaxed">{description}</p>
        )}
        <form onSubmit={submit} className="space-y-4">
          {fields.map((field) => (
            <label key={field.name} className="block">
              <span className="block text-[10px] tracking-[2px] uppercase text-white/30 font-semibold mb-2">
                {field.label}{field.required && " *"}
              </span>
              {field.type === "textarea" ? (
                <textarea
                  required={field.required}
                  rows={4}
                  value={values[field.name] || ""}
                  onChange={(e) => set(field.name, e.target.value)}
                  className="w-full bg-transparent border border-white/15 px-4 py-3 text-white placeholder-white/30 focus:border-[#C8943E] outline-none transition-colors resize-none"
                />
              ) : (
                <input
                  type={field.type || "text"}
                  required={field.required}
                  value={values[field.name] || ""}
                  onChange={(e) => set(field.name, e.target.value)}
                  placeholder={field.placeholder}
                  className="w-full bg-transparent border border-white/15 px-4 py-3 text-white placeholder-white/30 focus:border-[#C8943E] outline-none transition-colors"
                />
              )}
            </label>
          ))}
          <label className="flex items-start gap-3 text-xs text-white/40 font-light pt-2 leading-relaxed">
            <input
              type="checkbox"
              checked={consent}
              onChange={(e) => setConsent(e.target.checked)}
              className="mt-0.5 accent-[#C8943E]"
            />
            <span>
              Я согласен(а) на обработку персональных данных в соответствии с{" "}
              <a href="/privacy" className="underline hover:text-white">политикой конфиденциальности</a>.
            </span>
          </label>
          {error && <p className="text-xs text-red-400">{error}</p>}
          <button
            type="submit"
            disabled={status === "sending"}
            className="w-full px-10 py-4 bg-[#C8943E] text-white text-xs font-semibold tracking-[2px] uppercase hover:bg-[#D4A854] transition-all disabled:opacity-50"
          >
            {status === "sending" ? "Отправляем…" : buttonText}
          </button>
        </form>
      </div>
    </section>
  );
}
