"use client";
import { useEffect, useState } from "react";
import { useCartStore } from "@/lib/stores/cart";
import { formatPrice } from "@/lib/utils";
const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

export default function CheckoutPage() {
  const { cartId, items, total, clearCart } = useCartStore();
  const [locations, setLocations] = useState<any[]>([]);
  const [submitting, setSubmitting] = useState(false);
  const [success, setSuccess] = useState<any>(null);
  const [form, setForm] = useState({ customer_name: "", customer_phone: "", customer_email: "", comment: "", pickup_location_id: "" });

  useEffect(() => {
    fetch(`${API}/orders/locations`).then(r=>r.json()).then(d=>{
      setLocations(d.items||[]);
      if (d.items?.length===1) setForm(f=>({...f,pickup_location_id:d.items[0].id}));
    }).catch(()=>{});
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!cartId||!form.customer_name||!form.customer_phone) return;
    setSubmitting(true);
    try {
      const res = await fetch(`${API}/orders/cart/${cartId}/checkout`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(form)});
      if (!res.ok) throw new Error((await res.json()).detail||"Ошибка");
      setSuccess(await res.json()); clearCart();
    } catch(e:any) { alert(e.message); }
    setSubmitting(false);
  };

  if (success) return (
    <div className="min-h-screen flex items-center justify-center bg-[#F6F3EF] px-6">
      <div className="max-w-md text-center">
        <p className="font-display text-5xl text-[#C8943E] mb-6">{success.order_number}</p>
        <h1 className="font-display text-3xl mb-3">Заказ оформлен</h1>
        <p className="text-gray-500 mb-8 font-light">Мы позвоним для подтверждения в ближайшее время</p>
        <a href="/" className="px-8 py-3 bg-[#C8943E] text-white text-xs font-semibold tracking-[2px] uppercase">На главную</a>
      </div>
    </div>
  );

  if (!items.length) return (
    <div className="min-h-screen flex items-center justify-center">
      <div className="text-center">
        <p className="font-display text-3xl text-gray-300 mb-3">Корзина пуста</p>
        <a href="/catalog" className="text-[#C8943E] text-sm font-semibold">Перейти в каталог</a>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen bg-[#FDFCFA]">
      <div className="max-w-5xl mx-auto px-6 py-16">
        <h1 className="font-display text-3xl mb-10">Оформление заказа</h1>
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-12">
          <form onSubmit={handleSubmit} className="lg:col-span-3 space-y-6">
            <div className="bg-white border border-gray-100 p-8 space-y-5">
              <h2 className="font-display text-xl">Контактные данные</h2>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold tracking-wider uppercase text-gray-400 mb-2">Имя</label>
                  <input type="text" required value={form.customer_name} onChange={e=>setForm({...form,customer_name:e.target.value})}
                    className="w-full px-4 py-3 border border-gray-200 text-sm focus:border-[#C8943E] focus:ring-0 outline-none transition-colors" />
                </div>
                <div>
                  <label className="block text-xs font-semibold tracking-wider uppercase text-gray-400 mb-2">Телефон</label>
                  <input type="tel" required value={form.customer_phone} onChange={e=>setForm({...form,customer_phone:e.target.value})}
                    className="w-full px-4 py-3 border border-gray-200 text-sm focus:border-[#C8943E] focus:ring-0 outline-none transition-colors" />
                </div>
              </div>
            </div>
            {locations.length>0 && (
              <div className="bg-white border border-gray-100 p-8 space-y-4">
                <h2 className="font-display text-xl">Точка самовывоза</h2>
                {locations.map(loc=>(
                  <label key={loc.id} className={`flex items-start gap-4 p-5 border cursor-pointer transition-colors ${form.pickup_location_id===loc.id?"border-[#C8943E] bg-[#FEF5E7]":"border-gray-200 hover:border-gray-300"}`}>
                    <input type="radio" name="loc" checked={form.pickup_location_id===loc.id} onChange={()=>setForm({...form,pickup_location_id:loc.id})} className="mt-1" />
                    <div><p className="font-medium">{loc.name}</p><p className="text-sm text-gray-500 font-light">{loc.address}</p></div>
                  </label>
                ))}
              </div>
            )}
            <button type="submit" disabled={submitting}
              className="w-full py-4 bg-[#C8943E] text-white text-xs font-semibold tracking-[2px] uppercase hover:bg-[#D4A854] transition-all disabled:opacity-50">
              {submitting ? "Оформление..." : `Оформить — ${formatPrice(total)}`}
            </button>
          </form>
          <div className="lg:col-span-2">
            <div className="bg-white border border-gray-100 p-8 sticky top-24">
              <h2 className="font-display text-xl mb-6">Ваш заказ</h2>
              {items.map(item=>(
                <div key={item.product_id} className="flex justify-between text-sm mb-3 pb-3 border-b border-gray-50">
                  <div><p className="font-medium">{item.product_name}</p><p className="text-gray-400 text-xs font-light">{item.quantity} x {formatPrice(item.price)}</p></div>
                  <p className="font-semibold">{formatPrice(item.total)}</p>
                </div>
              ))}
              <div className="flex justify-between mt-4 pt-2"><span className="font-medium">Итого:</span><span className="text-xl font-semibold">{formatPrice(total)}</span></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
