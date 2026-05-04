"use client";
import { create } from "zustand";
const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

async function api(path: string, opts?: RequestInit) {
  const res = await fetch(`${API}${path}`, { ...opts, headers: { "Content-Type": "application/json", ...opts?.headers } });
  if (!res.ok) throw new Error("Cart error");
  return res.json();
}

interface CartItem { product_id: string; product_name: string; quantity: number; price: number; total: number; image_url?: string; }
interface CartState {
  cartId: string | null; items: CartItem[]; itemsCount: number; total: number;
  isOpen: boolean; loading: boolean;
  openCart: () => void; closeCart: () => void; toggleCart: () => void;
  initCart: () => Promise<void>;
  addItem: (productId: string, qty?: number) => Promise<void>;
  updateItem: (productId: string, qty: number) => Promise<void>;
  removeItem: (productId: string) => Promise<void>;
  clearCart: () => void;
}

export const useCartStore = create<CartState>((set, get) => ({
  cartId: null, items: [], itemsCount: 0, total: 0, isOpen: false, loading: false,
  openCart: () => set({ isOpen: true }),
  closeCart: () => set({ isOpen: false }),
  toggleCart: () => set((s) => ({ isOpen: !s.isOpen })),

  initCart: async () => {
    if (typeof window === "undefined") return;
    const saved = localStorage.getItem("cart_id");
    if (saved) {
      try { const c = await api(`/orders/cart/${saved}`);
        set({ cartId: c.id, items: c.items||[], itemsCount: c.items_count||0, total: c.total||0 }); return;
      } catch { localStorage.removeItem("cart_id"); }
    }
    try { const c = await api("/orders/cart", { method: "POST", body: JSON.stringify({}) });
      localStorage.setItem("cart_id", c.id); set({ cartId: c.id }); } catch {}
  },

  addItem: async (productId, qty = 1) => {
    let cid = get().cartId;
    if (!cid) { const c = await api("/orders/cart",{method:"POST",body:JSON.stringify({})});
      cid = c.id; localStorage.setItem("cart_id",c.id); set({cartId:c.id}); }
    set({ loading: true });
    try { const c = await api(`/orders/cart/${cid}/items`,{method:"POST",body:JSON.stringify({product_id:productId,quantity:qty})});
      set({ items:c.items||[], itemsCount:c.items_count||0, total:c.total||0, isOpen:true, loading:false });
    } catch { set({ loading: false }); }
  },

  updateItem: async (productId, qty) => {
    const cid = get().cartId; if (!cid) return; set({ loading: true });
    try { const c = await api(`/orders/cart/${cid}/items/${productId}`,{method:"PATCH",body:JSON.stringify({quantity:qty})});
      set({ items:c.items||[], itemsCount:c.items_count||0, total:c.total||0, loading:false });
    } catch { set({ loading: false }); }
  },

  removeItem: async (productId) => get().updateItem(productId, 0),
  clearCart: () => { localStorage.removeItem("cart_id"); set({ cartId:null, items:[], itemsCount:0, total:0, isOpen:false }); },
}));
