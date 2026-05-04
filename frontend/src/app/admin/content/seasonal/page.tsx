"use client";
import { useEffect, useState } from "react";
import { contentApi } from "@/lib/api/client";
import { slugify } from "@/lib/utils";

const empty = () => ({
  slug: "",
  title: "",
  description: "",
  content: "",
  season: "spring",
  active_from: "",
  active_until: "",
  cta_text: "",
  cta_url: "",
  status: "draft",
});

export default function AdminSeasonal() {
  const [items, setItems] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState<any | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = () => {
    setLoading(true);
    contentApi.seasonal
      .list()
      .then((d) => setItems(d.items || []))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  };
  useEffect(load, []);

  const save = async () => {
    if (!editing) return;
    try {
      const data = { ...editing };
      if (!data.slug) data.slug = slugify(data.title);
      // Empty date strings → null so backend accepts
      if (!data.active_from) data.active_from = null;
      if (!data.active_until) data.active_until = null;
      if (data.id) {
        const { id, created_at, updated_at, ...patch } = data;
        await contentApi.seasonal.update(id, patch);
      } else {
        await contentApi.seasonal.create(data);
      }
      setEditing(null);
      load();
    } catch (e: any) {
      setError(e.message);
    }
  };

  const remove = async (id: string) => {
    if (!confirm("Удалить сезонную страницу?")) return;
    await contentApi.seasonal.delete(id).then(load).catch((e) => setError(e.message));
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h2 className="font-display text-2xl">Сезонные страницы</h2>
        <button onClick={() => setEditing(empty())} className="text-xs font-semibold tracking-widest uppercase bg-gray-900 text-white px-5 py-2.5 hover:bg-[#C8943E] transition-colors">
          + Новая страница
        </button>
      </div>
      <p className="text-sm text-gray-500 font-light mb-6 max-w-2xl">
        Куличи, пряничный домик, масленица, 1 сентября — страницы автоматически активируются по датам.
      </p>

      {error && <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 text-sm mb-4">{error}</div>}

      <div className="bg-white border border-gray-100">
        {loading ? <div className="px-6 py-12 text-center text-gray-400 text-sm">Загрузка...</div>
          : items.length === 0 ? <div className="px-6 py-12 text-center text-gray-400 text-sm">Сезонных страниц нет</div>
          : (
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-100 text-[10px] uppercase tracking-widest text-gray-400">
                <th className="px-5 py-3 text-left font-semibold">Название</th>
                <th className="px-5 py-3 text-left font-semibold">Сезон</th>
                <th className="px-5 py-3 text-left font-semibold">Период</th>
                <th className="px-5 py-3 text-center font-semibold">Статус</th>
                <th className="px-5 py-3 text-right font-semibold">Действия</th>
              </tr>
            </thead>
            <tbody>
              {items.map((p) => (
                <tr key={p.id} className="border-b border-gray-50 hover:bg-gray-50/50">
                  <td className="px-5 py-3 font-medium">{p.title}</td>
                  <td className="px-5 py-3 text-xs text-gray-500">{p.season}</td>
                  <td className="px-5 py-3 text-xs text-gray-500">
                    {p.active_from ? new Date(p.active_from).toLocaleDateString("ru-RU") : "—"} → {p.active_until ? new Date(p.active_until).toLocaleDateString("ru-RU") : "—"}
                  </td>
                  <td className="px-5 py-3 text-center">
                    <span className={`inline-block px-2 py-0.5 text-[10px] font-semibold ${p.status === "published" ? "bg-green-100 text-green-700" : "bg-amber-100 text-amber-700"}`}>
                      {p.status === "published" ? "Опубликована" : "Черновик"}
                    </span>
                  </td>
                  <td className="px-5 py-3 text-right space-x-3">
                    <a href={`/seasonal/${p.slug}`} target="_blank" rel="noreferrer" className="text-xs text-gray-500 hover:text-gray-900">Открыть</a>
                    <button onClick={() => setEditing({ ...p })} className="text-xs text-[#C8943E] font-semibold">Изменить</button>
                    <button onClick={() => remove(p.id)} className="text-xs text-red-500 hover:text-red-700">Удалить</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {editing && (
        <div className="fixed inset-0 bg-black/40 z-50 flex items-center justify-center p-4 overflow-y-auto">
          <div className="bg-white max-w-3xl w-full max-h-[90vh] overflow-y-auto">
            <div className="px-6 py-4 border-b border-gray-100 flex items-center justify-between sticky top-0 bg-white z-10">
              <h3 className="font-display text-xl">{editing.id ? "Редактировать" : "Новая сезонная страница"}</h3>
              <button onClick={() => setEditing(null)} className="text-gray-400 hover:text-gray-900 text-2xl">×</button>
            </div>
            <div className="p-6 space-y-4">
              <Field label="Название"><input value={editing.title || ""} onChange={(e) => setEditing({ ...editing, title: e.target.value })} className="w-full border border-gray-200 px-4 py-2 text-sm" /></Field>
              <Field label="Slug"><input value={editing.slug || ""} onChange={(e) => setEditing({ ...editing, slug: e.target.value })} placeholder={editing.title ? slugify(editing.title) : ""} className="w-full border border-gray-200 px-4 py-2 text-sm font-mono" /></Field>
              <div className="grid grid-cols-3 gap-3">
                <Field label="Сезон">
                  <select value={editing.season || "spring"} onChange={(e) => setEditing({ ...editing, season: e.target.value })} className="w-full border border-gray-200 px-3 py-2 text-sm">
                    <option value="spring">Весна</option>
                    <option value="summer">Лето</option>
                    <option value="autumn">Осень</option>
                    <option value="winter">Зима</option>
                    <option value="easter">Пасха</option>
                    <option value="newyear">Новый год</option>
                    <option value="march8">8 марта</option>
                    <option value="back2school">1 сентября</option>
                  </select>
                </Field>
                <Field label="Активна с">
                  <input type="date" value={editing.active_from?.slice(0, 10) || ""} onChange={(e) => setEditing({ ...editing, active_from: e.target.value ? new Date(e.target.value).toISOString() : "" })} className="w-full border border-gray-200 px-3 py-2 text-sm" />
                </Field>
                <Field label="Активна до">
                  <input type="date" value={editing.active_until?.slice(0, 10) || ""} onChange={(e) => setEditing({ ...editing, active_until: e.target.value ? new Date(e.target.value).toISOString() : "" })} className="w-full border border-gray-200 px-3 py-2 text-sm" />
                </Field>
              </div>
              <Field label="Описание"><textarea value={editing.description || ""} onChange={(e) => setEditing({ ...editing, description: e.target.value })} rows={2} className="w-full border border-gray-200 px-4 py-2 text-sm" /></Field>
              <Field label="Содержимое (Markdown)"><textarea value={editing.content || ""} onChange={(e) => setEditing({ ...editing, content: e.target.value })} rows={10} className="w-full border border-gray-200 px-4 py-2 text-xs font-mono" /></Field>
              <div className="grid grid-cols-2 gap-3">
                <Field label="CTA текст"><input value={editing.cta_text || ""} onChange={(e) => setEditing({ ...editing, cta_text: e.target.value })} className="w-full border border-gray-200 px-3 py-2 text-sm" /></Field>
                <Field label="CTA URL"><input value={editing.cta_url || ""} onChange={(e) => setEditing({ ...editing, cta_url: e.target.value })} className="w-full border border-gray-200 px-3 py-2 text-sm font-mono" /></Field>
              </div>
              <Field label="Статус">
                <select value={editing.status || "draft"} onChange={(e) => setEditing({ ...editing, status: e.target.value })} className="w-full border border-gray-200 px-3 py-2 text-sm">
                  <option value="draft">Черновик</option>
                  <option value="published">Опубликована</option>
                  <option value="archived">Архив</option>
                </select>
              </Field>
            </div>
            <div className="px-6 py-4 border-t border-gray-100 flex justify-end gap-3 sticky bottom-0 bg-white">
              <button onClick={() => setEditing(null)} className="px-5 py-2.5 text-xs font-semibold tracking-widest uppercase border border-gray-200 text-gray-500">Отмена</button>
              <button onClick={save} className="px-5 py-2.5 text-xs font-semibold tracking-widest uppercase bg-gray-900 text-white hover:bg-[#C8943E] transition-colors">Сохранить</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <label className="text-[10px] uppercase tracking-widest text-gray-400 mb-1 block">{label}</label>
      {children}
    </div>
  );
}
