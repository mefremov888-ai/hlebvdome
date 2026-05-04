"use client";
import { useEffect, useState } from "react";
import { contentApi } from "@/lib/api/client";

const empty = () => ({ question: "", answer: "", category: "general", sort_order: 0, is_active: true });

export default function AdminFaq() {
  const [items, setItems] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState<any | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = () => {
    setLoading(true);
    contentApi.faq.public()
      .then((d) => setItems(d.items || []))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  };
  useEffect(load, []);

  const save = async () => {
    if (!editing) return;
    try {
      const data = { ...editing };
      if (data.id) {
        const { id, ...patch } = data;
        await contentApi.faq.update(id, patch);
      } else {
        await contentApi.faq.create(data);
      }
      setEditing(null);
      load();
    } catch (e: any) {
      setError(e.message);
    }
  };

  const remove = async (id: string) => {
    if (!confirm("Удалить вопрос?")) return;
    await contentApi.faq.delete(id).then(load).catch((e) => setError(e.message));
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h2 className="font-display text-2xl">FAQ</h2>
        <button onClick={() => setEditing(empty())} className="text-xs font-semibold tracking-widest uppercase bg-gray-900 text-white px-5 py-2.5 hover:bg-[#C8943E] transition-colors">
          + Новый вопрос
        </button>
      </div>
      <p className="text-sm text-gray-500 font-light mb-6 max-w-2xl">
        Часто задаваемые вопросы. Опубликованные попадают в FAQPage Schema.org для поисковиков.
      </p>

      {error && <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 text-sm mb-4">{error}</div>}

      <div className="bg-white border border-gray-100">
        {loading ? <div className="px-6 py-12 text-center text-gray-400 text-sm">Загрузка...</div>
          : items.length === 0 ? <div className="px-6 py-12 text-center text-gray-400 text-sm">Вопросов пока нет</div>
          : items.map((q) => (
            <div key={q.id} className="px-6 py-4 border-b border-gray-50 hover:bg-gray-50/50 flex items-start justify-between gap-4">
              <div className="flex-1 min-w-0">
                <p className="font-semibold text-sm">{q.question}</p>
                <p className="text-sm text-gray-500 font-light mt-1 line-clamp-2">{q.answer}</p>
                <p className="text-[10px] uppercase tracking-widest text-gray-400 mt-2">
                  {q.category} · порядок: {q.sort_order} · {q.is_active ? "активен" : "скрыт"}
                </p>
              </div>
              <div className="shrink-0 space-x-3">
                <button onClick={() => setEditing({ ...q })} className="text-xs text-[#C8943E] font-semibold">Изменить</button>
                <button onClick={() => remove(q.id)} className="text-xs text-red-500 hover:text-red-700">Удалить</button>
              </div>
            </div>
          ))}
      </div>

      {editing && (
        <div className="fixed inset-0 bg-black/40 z-50 flex items-center justify-center p-4">
          <div className="bg-white max-w-2xl w-full max-h-[90vh] overflow-y-auto">
            <div className="px-6 py-4 border-b border-gray-100 flex items-center justify-between">
              <h3 className="font-display text-xl">{editing.id ? "Редактировать вопрос" : "Новый вопрос"}</h3>
              <button onClick={() => setEditing(null)} className="text-gray-400 hover:text-gray-900 text-2xl">×</button>
            </div>
            <div className="p-6 space-y-4">
              <Field label="Вопрос"><input value={editing.question || ""} onChange={(e) => setEditing({ ...editing, question: e.target.value })} className="w-full border border-gray-200 px-4 py-2 text-sm" /></Field>
              <Field label="Ответ"><textarea value={editing.answer || ""} onChange={(e) => setEditing({ ...editing, answer: e.target.value })} rows={6} className="w-full border border-gray-200 px-4 py-2 text-sm" /></Field>
              <div className="grid grid-cols-3 gap-3">
                <Field label="Категория"><input value={editing.category || "general"} onChange={(e) => setEditing({ ...editing, category: e.target.value })} className="w-full border border-gray-200 px-3 py-2 text-sm" /></Field>
                <Field label="Порядок сортировки"><input type="number" value={editing.sort_order || 0} onChange={(e) => setEditing({ ...editing, sort_order: parseInt(e.target.value) || 0 })} className="w-full border border-gray-200 px-3 py-2 text-sm" /></Field>
                <Field label="Активен">
                  <select value={editing.is_active ? "1" : "0"} onChange={(e) => setEditing({ ...editing, is_active: e.target.value === "1" })} className="w-full border border-gray-200 px-3 py-2 text-sm">
                    <option value="1">Да</option>
                    <option value="0">Нет</option>
                  </select>
                </Field>
              </div>
            </div>
            <div className="px-6 py-4 border-t border-gray-100 flex justify-end gap-3">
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
