"use client";
import { useEffect, useState } from "react";
import { contentApi, agentsApi } from "@/lib/api/client";
import { slugify } from "@/lib/utils";

const empty = () => ({
  slug: "",
  title: "",
  excerpt: "",
  content: "",
  category: "general",
  tags: [],
  read_time_minutes: 5,
  status: "draft",
});

export default function AdminBlog() {
  const [items, setItems] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<string>("");
  const [editing, setEditing] = useState<any | null>(null);
  const [generating, setGenerating] = useState(false);
  const [genKeyword, setGenKeyword] = useState("");
  const [error, setError] = useState<string | null>(null);

  const load = () => {
    setLoading(true);
    contentApi.blog
      .list({ status: filter || undefined, limit: 100 })
      .then((d) => setItems(d.items || []))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  };
  useEffect(load, [filter]);

  const save = async () => {
    if (!editing) return;
    try {
      const data = { ...editing };
      if (!data.slug) data.slug = slugify(data.title);
      if (typeof data.tags === "string") data.tags = data.tags.split(",").map((t: string) => t.trim()).filter(Boolean);
      if (data.id) {
        const { id, created_at, updated_at, ...patch } = data;
        await contentApi.blog.update(id, patch);
      } else {
        await contentApi.blog.create(data);
      }
      setEditing(null);
      load();
    } catch (e: any) {
      setError(e.message);
    }
  };

  const remove = async (id: string) => {
    if (!confirm("Удалить статью?")) return;
    await contentApi.blog.delete(id).then(load).catch((e) => setError(e.message));
  };

  const generate = async () => {
    if (!genKeyword.trim()) return;
    setGenerating(true);
    setError(null);
    try {
      const r = await agentsApi.run({
        agent: "content",
        target_type: "blog_article",
        task: `Создать статью по ключу: ${genKeyword}`,
        context: { keyword: genKeyword },
      });
      if (r.status === "completed") {
        setGenKeyword("");
        load();
      } else {
        setError(r.error || "Не удалось сгенерировать");
      }
    } catch (e: any) {
      setError(e.message);
    } finally {
      setGenerating(false);
    }
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h2 className="font-display text-2xl">Блог</h2>
        <button onClick={() => setEditing(empty())} className="text-xs font-semibold tracking-widest uppercase bg-gray-900 text-white px-5 py-2.5 hover:bg-[#C8943E] transition-colors">
          + Новая статья
        </button>
      </div>

      <div className="bg-white border border-[#E8E2DA] p-5 mb-6">
        <p className="text-[10px] font-bold tracking-widest uppercase text-[#C8943E] mb-2">AI-генерация (1500–2500 слов)</p>
        <div className="flex gap-3">
          <input value={genKeyword} onChange={(e) => setGenKeyword(e.target.value)} placeholder="Ключевое слово: история удмуртской выпечки" className="flex-1 border border-gray-200 px-4 py-2.5 text-sm focus:outline-none focus:border-[#C8943E]" />
          <button onClick={generate} disabled={generating || !genKeyword.trim()} className="px-5 py-2.5 text-xs font-semibold tracking-widest uppercase bg-[#C8943E] text-white disabled:opacity-50 hover:bg-[#A67830] transition-colors">
            {generating ? "Генерация..." : "Сгенерировать"}
          </button>
        </div>
      </div>

      <div className="flex gap-2 mb-5">
        {[["", "Все"], ["published", "Опубликовано"], ["draft", "Черновики"]].map(([v, l]) => (
          <button key={v} onClick={() => setFilter(v)} className={`px-4 py-1.5 text-xs font-medium ${filter === v ? "bg-gray-900 text-white" : "bg-white text-gray-500 border border-gray-100"}`}>{l}</button>
        ))}
      </div>

      {error && <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 text-sm mb-4">{error}</div>}

      <div className="bg-white border border-gray-100">
        {loading ? <div className="px-6 py-12 text-center text-gray-400 text-sm">Загрузка...</div>
          : items.length === 0 ? <div className="px-6 py-12 text-center text-gray-400 text-sm">Статей пока нет</div>
          : (
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-100 text-[10px] uppercase tracking-widest text-gray-400">
                <th className="px-5 py-3 text-left font-semibold">Заголовок</th>
                <th className="px-5 py-3 text-left font-semibold">Категория</th>
                <th className="px-5 py-3 text-center font-semibold">Чтение</th>
                <th className="px-5 py-3 text-center font-semibold">Статус</th>
                <th className="px-5 py-3 text-center font-semibold">Источник</th>
                <th className="px-5 py-3 text-right font-semibold">Действия</th>
              </tr>
            </thead>
            <tbody>
              {items.map((a) => (
                <tr key={a.id} className="border-b border-gray-50 hover:bg-gray-50/50">
                  <td className="px-5 py-3 font-medium">{a.title}</td>
                  <td className="px-5 py-3 text-xs text-gray-500">{a.category}</td>
                  <td className="px-5 py-3 text-center text-xs text-gray-500">{a.read_time_minutes} мин</td>
                  <td className="px-5 py-3 text-center">
                    <span className={`inline-block px-2 py-0.5 text-[10px] font-semibold ${a.status === "published" ? "bg-green-100 text-green-700" : "bg-amber-100 text-amber-700"}`}>
                      {a.status === "published" ? "Опубликована" : "Черновик"}
                    </span>
                  </td>
                  <td className="px-5 py-3 text-center text-xs text-gray-400">{a.generated_by === "claude" ? "AI" : "Человек"}</td>
                  <td className="px-5 py-3 text-right space-x-3">
                    <a href={`/blog/${a.slug}`} target="_blank" rel="noreferrer" className="text-xs text-gray-500 hover:text-gray-900">Открыть</a>
                    <button onClick={() => setEditing({ ...a })} className="text-xs text-[#C8943E] font-semibold">Изменить</button>
                    <button onClick={() => remove(a.id)} className="text-xs text-red-500 hover:text-red-700">Удалить</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {editing && <BlogEditor data={editing} onChange={setEditing} onSave={save} onCancel={() => setEditing(null)} />}
    </div>
  );
}

function BlogEditor({ data, onChange, onSave, onCancel }: any) {
  const update = (k: string, v: any) => onChange({ ...data, [k]: v });
  const tagsStr = Array.isArray(data.tags) ? data.tags.join(", ") : data.tags || "";

  return (
    <div className="fixed inset-0 bg-black/40 z-50 flex items-center justify-center p-4 overflow-y-auto">
      <div className="bg-white max-w-4xl w-full max-h-[90vh] overflow-y-auto">
        <div className="px-6 py-4 border-b border-gray-100 flex items-center justify-between sticky top-0 bg-white z-10">
          <h3 className="font-display text-xl">{data.id ? "Редактировать статью" : "Новая статья"}</h3>
          <button onClick={onCancel} className="text-gray-400 hover:text-gray-900 text-2xl">×</button>
        </div>
        <div className="p-6 space-y-4">
          <Field label="Заголовок">
            <input value={data.title || ""} onChange={(e) => update("title", e.target.value)} className="w-full border border-gray-200 px-4 py-2 text-sm focus:outline-none focus:border-[#C8943E]" />
          </Field>
          <Field label="Slug" hint="Пусто — сгенерируется из заголовка">
            <input value={data.slug || ""} onChange={(e) => update("slug", e.target.value)} placeholder={data.title ? slugify(data.title) : ""} className="w-full border border-gray-200 px-4 py-2 text-sm font-mono focus:outline-none focus:border-[#C8943E]" />
          </Field>
          <div className="grid grid-cols-3 gap-3">
            <Field label="Категория">
              <input value={data.category || ""} onChange={(e) => update("category", e.target.value)} className="w-full border border-gray-200 px-3 py-2 text-sm" />
            </Field>
            <Field label="Время чтения, мин">
              <input type="number" value={data.read_time_minutes || 5} onChange={(e) => update("read_time_minutes", parseInt(e.target.value) || 5)} className="w-full border border-gray-200 px-3 py-2 text-sm" />
            </Field>
            <Field label="Статус">
              <select value={data.status || "draft"} onChange={(e) => update("status", e.target.value)} className="w-full border border-gray-200 px-3 py-2 text-sm">
                <option value="draft">Черновик</option>
                <option value="published">Опубликована</option>
                <option value="archived">Архив</option>
              </select>
            </Field>
          </div>
          <Field label="Анонс (excerpt)">
            <textarea value={data.excerpt || ""} onChange={(e) => update("excerpt", e.target.value)} rows={2} className="w-full border border-gray-200 px-4 py-2 text-sm focus:outline-none focus:border-[#C8943E]" />
          </Field>
          <Field label="Теги (через запятую)">
            <input value={tagsStr} onChange={(e) => update("tags", e.target.value)} className="w-full border border-gray-200 px-4 py-2 text-sm focus:outline-none focus:border-[#C8943E]" />
          </Field>
          <Field label="Содержимое (Markdown)">
            <textarea value={data.content || ""} onChange={(e) => update("content", e.target.value)} rows={20} className="w-full border border-gray-200 px-4 py-2 text-xs font-mono focus:outline-none focus:border-[#C8943E]" />
          </Field>
        </div>
        <div className="px-6 py-4 border-t border-gray-100 flex justify-end gap-3 sticky bottom-0 bg-white">
          <button onClick={onCancel} className="px-5 py-2.5 text-xs font-semibold tracking-widest uppercase border border-gray-200 text-gray-500">Отмена</button>
          <button onClick={onSave} className="px-5 py-2.5 text-xs font-semibold tracking-widest uppercase bg-gray-900 text-white hover:bg-[#C8943E] transition-colors">Сохранить</button>
        </div>
      </div>
    </div>
  );
}

function Field({ label, hint, children }: { label: string; hint?: string; children: React.ReactNode }) {
  return (
    <div>
      <label className="text-[10px] uppercase tracking-widest text-gray-400 mb-1 block">{label}</label>
      {children}
      {hint && <p className="text-[10px] text-gray-400 mt-1">{hint}</p>}
    </div>
  );
}
