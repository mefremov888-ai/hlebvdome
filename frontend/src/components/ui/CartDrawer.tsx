"use client";

import { useEffect } from "react";
import { useCartStore } from "@/lib/stores/cart";
import { formatPrice } from "@/lib/utils";

export function CartDrawer() {
  const { isOpen, closeCart, items, itemsCount, total, loading, updateItem, removeItem } = useCartStore();

  useEffect(() => {
    const handler = (e: KeyboardEvent) => { if (e.key === "Escape") closeCart(); };
    document.addEventListener("keydown", handler);
    return () => document.removeEventListener("keydown", handler);
  }, [closeCart]);

  if (!isOpen) return null;

  return (
    <>
      <div className="fixed inset-0 bg-black/30 z-40 backdrop-blur-sm" onClick={closeCart} />
      <div className="fixed right-0 top-0 h-full w-full max-w-md bg-white shadow-2xl z-50 flex flex-col">
        <div className="px-6 py-5 border-b flex items-center justify-between">
          <h2 className="font-display text-xl">Корзина <span className="text-sm text-gray-400 font-body font-normal">({itemsCount})</span></h2>
          <button onClick={closeCart} className="text-gray-400 hover:text-gray-600 text-2xl leading-none">&times;</button>
        </div>

        <div className="flex-1 overflow-y-auto">
          {items.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full text-gray-400 px-8 text-center">
              <p className="text-lg font-display mb-2">Пока пусто</p>
              <p className="text-sm">Добавьте товары из каталога</p>
              <button onClick={closeCart} className="mt-6 text-gold text-sm font-semibold hover:underline">
                В каталог
              </button>
            </div>
          ) : (
            <div className="divide-y">
              {items.map((item) => (
                <div key={item.product_id} className="px-6 py-4 flex gap-4">
                  <div className="w-16 h-16 rounded bg-gray-100 overflow-hidden shrink-0 flex items-center justify-center text-gray-300 text-sm">
                    {item.image_url ? <img src={item.image_url} alt="" className="w-full h-full object-cover" /> : "Фото"}
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium truncate">{item.product_name}</p>
                    <p className="text-xs text-gray-400 mt-0.5">{formatPrice(item.price)} / шт</p>
                    <div className="flex items-center gap-2 mt-2">
                      <button onClick={() => updateItem(item.product_id, item.quantity - 1)} disabled={loading}
                        className="w-7 h-7 border flex items-center justify-center text-gray-500 hover:bg-gray-50 disabled:opacity-50 text-sm">-</button>
                      <span className="text-sm font-medium w-5 text-center">{item.quantity}</span>
                      <button onClick={() => updateItem(item.product_id, item.quantity + 1)} disabled={loading}
                        className="w-7 h-7 border flex items-center justify-center text-gray-500 hover:bg-gray-50 disabled:opacity-50 text-sm">+</button>
                    </div>
                  </div>
                  <div className="text-right shrink-0">
                    <p className="text-sm font-semibold">{formatPrice(item.total)}</p>
                    <button onClick={() => removeItem(item.product_id)} className="text-xs text-red-400 hover:text-red-600 mt-1">Удалить</button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {items.length > 0 && (
          <div className="px-6 py-5 border-t space-y-3">
            <div className="flex justify-between items-center">
              <span className="text-gray-500 text-sm">Итого:</span>
              <span className="text-xl font-semibold">{formatPrice(total)}</span>
            </div>
            <a href="/checkout" onClick={closeCart}
              className="block w-full text-center py-3.5 bg-gold text-white text-sm font-semibold tracking-wider uppercase hover:bg-[#D4A854] transition-colors">
              Оформить заказ
            </a>
          </div>
        )}
      </div>
    </>
  );
}

export function CartButton() {
  const { itemsCount, toggleCart, initCart } = useCartStore();
  useEffect(() => { initCart(); }, [initCart]);
  return (
    <button onClick={toggleCart} className="relative group" aria-label="Корзина">
      <span className="text-xs font-semibold tracking-widest uppercase text-gray-500 group-hover:text-gray-900 transition-colors">Корзина</span>
      {itemsCount > 0 && (
        <span className="absolute -top-2 -right-4 w-4 h-4 rounded-full bg-brand-orange text-white text-[10px] flex items-center justify-center font-bold">
          {itemsCount}
        </span>
      )}
    </button>
  );
}
