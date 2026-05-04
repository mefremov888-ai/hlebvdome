"use client";
import { useState } from "react";
const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";
const steps = [{key:"pending",label:"Принят"},{key:"confirmed",label:"Подтверждён"},{key:"preparing",label:"Готовится"},{key:"ready",label:"Готов"},{key:"picked_up",label:"Выдан"}];

export default function TrackPage() {
  const [num, setNum] = useState(""); const [order, setOrder] = useState<any>(null); const [error, setError] = useState("");
  const handleTrack = async (e: React.FormEvent) => {
    e.preventDefault(); setError(""); setOrder(null);
    try { const r=await fetch(`${API}/orders/track/${num.trim()}`);
      if(!r.ok) { setError("Заказ не найден"); return; } setOrder(await r.json());
    } catch { setError("Ошибка соединения"); }
  };
  const idx = order ? steps.findIndex(s=>s.key===order.status) : -1;
  return (
    <div className="min-h-screen bg-[#F6F3EF] flex flex-col items-center px-6 py-20">
      <div className="w-full max-w-lg">
        <h1 className="font-display text-3xl text-center mb-8">Отслеживание заказа</h1>
        <form onSubmit={handleTrack} className="flex gap-3 mb-8">
          <input value={num} onChange={e=>setNum(e.target.value)} placeholder="ORD-20250101-001"
            className="flex-1 px-5 py-3 border border-gray-200 bg-white text-sm font-mono focus:border-[#C8943E] outline-none" />
          <button className="px-8 py-3 bg-[#C8943E] text-white text-xs font-semibold tracking-[2px] uppercase">Найти</button>
        </form>
        {error && <div className="p-4 bg-red-50 border border-red-200 text-red-700 text-sm mb-6 text-center">{error}</div>}
        {order && (
          <div className="bg-white border p-8">
            <div className="flex justify-between mb-8">
              <div><p className="font-mono font-bold text-lg">{order.order_number}</p></div>
              <p className="text-xl font-semibold">{new Intl.NumberFormat("ru-RU",{style:"currency",currency:"RUB",minimumFractionDigits:0}).format(order.total)}</p>
            </div>
            <div className="flex justify-between mb-4">
              {steps.map((s,i)=>(
                <div key={s.key} className="flex flex-col items-center flex-1">
                  <div className={`w-9 h-9 flex items-center justify-center text-xs font-bold mb-2 ${i<=idx?"bg-[#C8943E] text-white":"bg-gray-100 text-gray-400"}`}>{i+1}</div>
                  <p className={`text-[10px] text-center font-medium ${i<=idx?"text-[#C8943E]":"text-gray-400"}`}>{s.label}</p>
                </div>
              ))}
            </div>
            <div className="h-1 bg-gray-100 mt-2"><div className="h-full bg-[#C8943E] transition-all" style={{width:`${Math.max(5,(idx/(steps.length-1))*100)}%`}} /></div>
          </div>
        )}
      </div>
    </div>
  );
}
