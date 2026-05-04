"use client";
import { useState } from "react";
import { leadsApi } from "@/lib/api/client";

export default function ContactForm() {
  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [message, setMessage] = useState("");
  const [consent, setConsent] = useState(false);
  const [status, setStatus] = useState<"idle" | "sending" | "ok" | "error">("idle");
  const [error, setError] = useState<string | null>(null);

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
        form_slug: "contact",
        name,
        phone,
        message,
        source: "contacts_page",
      });
      setStatus("ok");
      setName("");
      setPhone("");
      setMessage("");
      setConsent(false);
    } catch (e: any) {
      setStatus("error");
      setError(e?.message || "Не удалось отправить. Попробуйте позже.");
    }
  };

  if (status === "ok") {
    return (
      <div className="bg-white border border-gray-100 p-8">
        <h2 className="font-display text-2xl mb-3">Спасибо!</h2>
        <p className="text-gray-500 font-light">
          Мы получили ваше сообщение и свяжемся с вами в ближайшее время.
        </p>
        <button
          onClick={() => setStatus("idle")}
          className="mt-5 text-xs font-bold uppercase tracking-widest text-[#C8943E] hover:underline"
        >
          Отправить ещё одно
        </button>
      </div>
    );
  }

  return (
    <form onSubmit={submit} className="bg-white border border-gray-100 p-6 md:p-8 space-y-4">
      <h2 className="font-display text-2xl mb-2">Напишите нам</h2>
      <div>
        <label className="text-[10px] font-bold uppercase tracking-widest text-gray-500 block mb-1">Имя</label>
        <input
          required
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          className="w-full border border-gray-200 px-3 py-2 text-sm focus:outline-none focus:border-[#C8943E]"
        />
      </div>
      <div>
        <label className="text-[10px] font-bold uppercase tracking-widest text-gray-500 block mb-1">Телефон</label>
        <input
          required
          type="tel"
          value={phone}
          onChange={(e) => setPhone(e.target.value)}
          placeholder="+7 ___ ___-__-__"
          className="w-full border border-gray-200 px-3 py-2 text-sm focus:outline-none focus:border-[#C8943E]"
        />
      </div>
      <div>
        <label className="text-[10px] font-bold uppercase tracking-widest text-gray-500 block mb-1">Сообщение</label>
        <textarea
          rows={5}
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          className="w-full border border-gray-200 px-3 py-2 text-sm focus:outline-none focus:border-[#C8943E] resize-none"
        />
      </div>
      <label className="flex items-start gap-2 text-xs text-gray-500">
        <input
          type="checkbox"
          checked={consent}
          onChange={(e) => setConsent(e.target.checked)}
          className="mt-0.5"
        />
        <span>
          Я согласен на обработку персональных данных в соответствии с{" "}
          <a href="/privacy" className="underline hover:text-[#C8943E]">политикой конфиденциальности</a>
        </span>
      </label>
      {error && <p className="text-xs text-red-600">{error}</p>}
      <button
        type="submit"
        disabled={status === "sending"}
        className="w-full bg-[#1A1A1A] text-white px-5 py-3 text-xs font-bold uppercase tracking-widest hover:bg-[#C8943E] transition disabled:opacity-50"
      >
        {status === "sending" ? "Отправляем…" : "Отправить"}
      </button>
    </form>
  );
}
