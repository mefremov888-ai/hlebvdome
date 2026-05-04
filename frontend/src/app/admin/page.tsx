"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { ordersApi, leadsApi, pagesApi } from "@/lib/api/client";
import { formatPrice } from "@/lib/utils";

export default function AdminDashboard() {
  const [stats, setStats] = useState({ orders: 0, pending: 0, leads: 0, pages: 0 });
  const [orders, setOrders] = useState<any[]>([]);

  useEffect(() => {
    Promise.all([
      ordersApi.list().catch(() => ({ items: [], total: 0 })),
      ordersApi.list({ status: "pending" }).catch(() => ({ total: 0 })),
      leadsApi.list({ limit: 3 }).catch(() => ({ total: 0 })),
      pagesApi.list({ limit: 1 }).catch(() => ({ total: 0 })),
    ]).then(([ordersRes, pendingRes, leadsRes, pagesRes]) => {
      setStats({ orders: ordersRes.total||0, pending: pendingRes.total||0, leads: leadsRes.total||0, pages: pagesRes.total||0 });
      setOrders((ordersRes.items||[]).slice(0, 5));
    });
  }, []);

  const statusMap: Record<string,{label:string;color:string}> = {
    pending:{label:"Новый",color:"bg-amber-100 text-amber-700"},
    confirmed:{label:"Подтверждён",color:"bg-blue-100 text-blue-700"},
    preparing:{label:"Готовится",color:"bg-orange-100 text-orange-700"},
    ready:{label:"Готов",color:"bg-green-100 text-green-700"},
    picked_up:{label:"Забран",color:"bg-gray-100 text-gray-600"},
    cancelled:{label:"Отменён",color:"bg-red-100 text-red-700"},
  };

  return (
    <div>
      <h2 className="font-display text-2xl mb-6">Обзор</h2>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        {[
          { label: "Новые заказы", value: stats.pending, href: "/admin/orders", urgent: stats.pending > 0 },
          { label: "Всего заказов", value: stats.orders, href: "/admin/orders" },
          { label: "Заявки", value: stats.leads, href: "/admin/leads" },
          { label: "Страницы", value: stats.pages, href: "/admin/pages" },
        ].map(card => (
          <Link key={card.label} href={card.href}
            className={`bg-white border p-5 hover:shadow-sm transition-shadow ${card.urgent ? "border-[#C8943E]" : "border-gray-100"}`}>
            <p className="text-xs font-semibold tracking-wider uppercase text-gray-400 mb-1">{card.label}</p>
            <p className="font-display text-3xl text-gray-900">{card.value}</p>
          </Link>
        ))}
      </div>
      <div className="bg-white border border-gray-100">
        <div className="px-6 py-4 border-b border-gray-50 flex justify-between items-center">
          <h3 className="font-semibold text-sm">Последние заказы</h3>
          <Link href="/admin/orders" className="text-xs text-[#C8943E] font-semibold">Все заказы</Link>
        </div>
        {orders.length === 0 ? <div className="px-6 py-8 text-center text-gray-400 text-sm font-light">Заказов пока нет</div>
        : orders.map(o => {
          const st = statusMap[o.status] || { label: o.status, color: "" };
          return (
            <div key={o.id} className="px-6 py-3 flex items-center justify-between border-b border-gray-50 hover:bg-gray-50/50">
              <div className="flex items-center gap-3">
                <span className="font-mono text-sm font-bold">{o.order_number}</span>
                <span className={`text-[10px] px-2 py-0.5 font-semibold ${st.color}`}>{st.label}</span>
              </div>
              <div className="flex items-center gap-4">
                <span className="text-sm text-gray-500">{o.customer_name || "—"}</span>
                <span className="text-sm font-semibold">{formatPrice(o.total)}</span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
