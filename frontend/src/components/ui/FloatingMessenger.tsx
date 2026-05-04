"use client";
import { useState } from "react";

export function FloatingMessenger({
  whatsappNumber = "+79991234567",
  telegramUsername = "uva_hleb",
  phoneNumber = "+73413051234",
}: {
  whatsappNumber?: string;
  telegramUsername?: string;
  phoneNumber?: string;
}) {
  const [open, setOpen] = useState(false);
  const waUrl = `https://wa.me/${whatsappNumber.replace(/[^0-9]/g, "")}?text=${encodeURIComponent("Здравствуйте! Хочу сделать заказ.")}`;
  const tgUrl = `https://t.me/${telegramUsername}`;

  return (
    <div className="fixed bottom-7 right-7 z-30 flex flex-col items-end gap-2.5">
      {open && (
        <div className="flex flex-col gap-2 mb-1">
          <a href={waUrl} target="_blank" rel="noopener noreferrer"
            className="flex items-center gap-3 bg-white pl-4 pr-5 py-2.5 shadow-lg hover:shadow-xl transition-shadow">
            <div className="w-9 h-9 rounded-full bg-[#25D366] flex items-center justify-center text-white text-sm font-bold shrink-0">W</div>
            <span className="text-sm font-medium text-gray-700">WhatsApp</span>
          </a>
          <a href={tgUrl} target="_blank" rel="noopener noreferrer"
            className="flex items-center gap-3 bg-white pl-4 pr-5 py-2.5 shadow-lg hover:shadow-xl transition-shadow">
            <div className="w-9 h-9 rounded-full bg-[#2AABEE] flex items-center justify-center text-white text-sm font-bold shrink-0">T</div>
            <span className="text-sm font-medium text-gray-700">Telegram</span>
          </a>
          <a href={`tel:${phoneNumber}`}
            className="flex items-center gap-3 bg-white pl-4 pr-5 py-2.5 shadow-lg hover:shadow-xl transition-shadow">
            <div className="w-9 h-9 rounded-full bg-gray-800 flex items-center justify-center text-white text-sm font-bold shrink-0">T</div>
            <span className="text-sm font-medium text-gray-700">Позвонить</span>
          </a>
        </div>
      )}
      <button onClick={() => setOpen(!open)}
        className={`w-14 h-14 shadow-lg flex items-center justify-center text-white transition-all duration-300 hover:scale-105 ${
          open ? "bg-gray-700" : "bg-gold hover:bg-[#D4A854]"
        }`}
        style={{ boxShadow: "0 4px 24px rgba(200,148,62,0.25)" }}
        aria-label="Связаться">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
          {open ? <path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/>
                 : <path d="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2z"/>}
        </svg>
      </button>
    </div>
  );
}
