"use client";
import { useEffect, useState } from "react";
import { contentApi, agentsApi } from "@/lib/api/client";
import { slugify, formatDate } from "@/lib/utils";

interface Recipe {
  id: string;
  slug: string;
  title: string;
  description?: string;
  difficulty?: string;
  servings?: number;
  prep_time_minutes?: number;
  cook_time_minutes?: number;
  ingredients?: any[];
  steps?: any[];
  status: string;
  generated_by?: string;
  published_at?: string | null;
  created_at: string;
  updated_at: string;
}

const empty = (): Partial<Recipe> & { ingredients: any[]; steps: any[] } => ({
  slug: "",
  title: "",
  description: "",
  difficulty: "easy",
  servings: 4,
  prep_time_minutes: 15,
  cook_time_minutes: 30,
  ingredients: [],
  steps: [],
  status: "draft",
});

export default function AdminRecipes() {
  const [items, setItems] = useState<Recipe[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<string>("");
  const [editing, setEditing] = useState<any | null>(null);
  const [generating, setGenerating] = useState(false);
  const [genKeyword, setGenKeyword] = useState("");
  const [error, setError] = useState<string | null>(null);

  const load = () => {
    setLoading(true);
    contentApi.recipes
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
      if (data.id) {
        const { id, created_at, updated_at, ...patch } = data;
        await contentApi.recipes.update(id, patch);
      } else {
        await contentApi.recipes.create(data);
      }
      setEditing(null);
      load();
    } catch (e: any) {
      setError(e.message);
    }
  };

  const remove = async (id: string) => {
    if (!confirm("Удалить рецепт?")) return;
    try {
      await contentApi.recipes.delete(id);
      load();
    } catch (e: any) {
      setError(e.message);
    }
  };

  const generate = async () => {
    if (!genKeyword.trim()) return;
    setGenerating(true);
    setError(null);
    try {
      const r = await agentsApi.run({
        agent: "content",
        target_type: "recipe",
        task: `Создать рецепт по ключу: ${genKeyword}`,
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
        <h2 className="font-display text-2xl">Рецепты</h2>
        <button
          onClick={() => setEditing(empty())}
          className="text-xs font-semibold tracking-widest uppercase bg-gray-900 text-white px-5 py-2.5 hover:bg-[#C8943E] transition-colors"
        >
          + Новый рецепт
        </button>
      </div>

      {/* AI generation */}
      <div className="bg-white border border-[#E8E2DA] p-5 mb-6">
        <p className="text-[10px] font-bold tracking-widest uppercase text-[#C8943E] mb-2">AI-генерация</p>
        <div className="flex gap-3">
          <input
            value={genKeyword}
            onChange={(e) => setGenKeyword(e.target.value)}
            placeholder="Ключевое слово, например: домашний хлеб с закваской"
            className="flex-1 border border-gray-200 px-4 py-2.5 text-sm focus:outline-none focus:border-[#C8943E]"
          />
          <button
            onClick={generate}
            disabled={generating || !genKeyword.trim()}
            className="px-5 py-2.5 text-xs font-semibold tracking-widest uppercase bg-[#C8943E] text-white disabled:opacity-50 hover:bg-[#A67830] transition-colors"
          >
            {generating ? "Генерация..." : "Сгенерировать"}
          </button>
        </div>
      </div>

      {/* Filter */}
      <div className="flex gap-2 mb-5">
        {[["", "Все"], ["published", "Опубликовано"], ["draft", "Черновики"]].map(([v, l]) => (
          <button
            key={v}
            onClick={() => setFilter(v)}
            className={`px-4 py-1.5 text-xs font-medium ${filter === v ? "bg-gray-900 text-white" : "bg-white text-gray-500 border border-gray-100"}`}
          >
            {l}
          </button>
        ))}
      </div>

      {error && <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 text-sm mb-4">{error}</div>}

      {/* Table */}
      <div className="bg-white border border-gray-100">
        {loading ? (
          <div className="px-6 py-12 text-center text-gray-400 text-sm">Загрузка...</div>
        ) : items.length === 0 ? (
          <div className="px-6 py-12 text-center text-gray-400 text-sm">Рецептов пока нет</div>
        ) : (
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-100 text-[10px] uppercase tracking-widest text-gray-400">
                <th className="px-5 py-3 text-left font-semibold">Название</th>
                <th className="px-5 py-3 text-left font-semibold">Slug</th>
                <th className="px-5 py-3 text-center font-semibold">Сложность</th>
                <th className="px-5 py-3 text-center font-semibold">Статус</th>
                <th className="px-5 py-3 text-center font-semibold">Источник</th>
                <th className="px-5 py-3 text-right font-semibold">Действия</th>
              </tr>
            </thead>
            <tbody>
              {items.map((r) => (
                <tr key={r.id} className="border-b border-gray-50 hover:bg-gray-50/50">
                  <td className="px-5 py-3 font-medium">{r.title}</td>
                  <td className="px-5 py-3 text-gray-500 font-mono text-xs">/{r.slug}</td>
                  <td className="px-5 py-3 text-center text-xs">
                    {r.difficulty === "easy" ? "Легко" : r.difficulty === "medium" ? "Средне" : "Сложно"}
                  </td>
                  <td className="px-5 py-3 text-center">
                    <span className={`inline-block px-2 py-0.5 text-[10px] font-semibold ${r.status === "published" ? "bg-green-100 text-green-700" : "bg-amber-100 text-amber-700"}`}>
                      {r.status === "published" ? "Опубликован" : "Черновик"}
                    </span>
                  </td>
                  <td className="px-5 py-3 text-center text-xs text-gray-400">
                    {r.generated_by === "claude" ? "AI" : "Человек"}
                  </td>
                  <td className="px-5 py-3 text-right space-x-3">
                    <a href={`/recipes/${r.slug}`} target="_blank" rel="noreferrer" className="text-xs text-gray-500 hover:text-gray-900">Открыть</a>
                    <button onClick={() => setEditing({ ...r, ingredients: r.ingredients || [], steps: r.steps || [] } as any)} className="text-xs text-[#C8943E] font-semibold">Изменить</button>
                    <button onClick={() => remove(r.id)} className="text-xs text-red-500 hover:text-red-700">Удалить</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {/* Editor modal */}
      {editing && <RecipeEditor data={editing} onChange={setEditing} onSave={save} onCancel={() => setEditing(null)} />}
    </div>
  );
}

function RecipeEditor({ data, onChange, onSave, onCancel }: any) {
  const update = (k: string, v: any) => onChange({ ...data, [k]: v });
  return (
    <div className="fixed inset-0 bg-black/40 z-50 flex items-center justify-center p-4 overflow-y-auto">
      <div className="bg-white max-w-3xl w-full max-h-[90vh] overflow-y-auto">
        <div className="px-6 py-4 border-b border-gray-100 flex items-center justify-between sticky top-0 bg-white z-10">
          <h3 className="font-display text-xl">{data.id ? "Редактировать рецепт" : "Новый рецепт"}</h3>
          <button onClick={onCancel} className="text-gray-400 hover:text-gray-900 text-2xl">×</button>
        </div>
        <div className="p-6 space-y-4">
          <Field label="Название">
            <input value={data.title || ""} onChange={(e) => update("title", e.target.value)} className="w-full border border-gray-200 px-4 py-2 text-sm focus:outline-none focus:border-[#C8943E]" />
          </Field>
          <Field label="Slug (URL)" hint="Оставьте пустым — сгенерируется из названия">
            <input value={data.slug || ""} onChange={(e) => update("slug", e.target.value)} placeholder={data.title ? slugify(data.title) : ""} className="w-full border border-gray-200 px-4 py-2 text-sm font-mono focus:outline-none focus:border-[#C8943E]" />
          </Field>
          <Field label="Описание">
            <textarea value={data.description || ""} onChange={(e) => update("description", e.target.value)} rows={3} className="w-full border border-gray-200 px-4 py-2 text-sm focus:outline-none focus:border-[#C8943E]" />
          </Field>
          <div className="grid grid-cols-4 gap-3">
            <Field label="Сложность">
              <select value={data.difficulty || "easy"} onChange={(e) => update("difficulty", e.target.value)} className="w-full border border-gray-200 px-3 py-2 text-sm">
                <option value="easy">Легко</option>
                <option value="medium">Средне</option>
                <option value="hard">Сложно</option>
              </select>
            </Field>
            <Field label="Порций"><input type="number" value={data.servings || 4} onChange={(e) => update("servings", parseInt(e.target.value) || 1)} className="w-full border border-gray-200 px-3 py-2 text-sm" /></Field>
            <Field label="Подготовка, мин"><input type="number" value={data.prep_time_minutes || 0} onChange={(e) => update("prep_time_minutes", parseInt(e.target.value) || 0)} className="w-full border border-gray-200 px-3 py-2 text-sm" /></Field>
            <Field label="Готовка, мин"><input type="number" value={data.cook_time_minutes || 0} onChange={(e) => update("cook_time_minutes", parseInt(e.target.value) || 0)} className="w-full border border-gray-200 px-3 py-2 text-sm" /></Field>
          </div>

          <Field label="Ингредиенты (JSON: [{name,amount,unit}, ...])">
            <textarea value={JSON.stringify(data.ingredients || [], null, 2)} onChange={(e) => { try { update("ingredients", JSON.parse(e.target.value)); } catch {} }} rows={5} className="w-full border border-gray-200 px-4 py-2 text-xs font-mono focus:outline-none focus:border-[#C8943E]" />
          </Field>
          <Field label="Шаги (JSON: [{step,text}, ...])">
            <textarea value={JSON.stringify(data.steps || [], null, 2)} onChange={(e) => { try { update("steps", JSON.parse(e.target.value)); } catch {} }} rows={5} className="w-full border border-gray-200 px-4 py-2 text-xs font-mono focus:outline-none focus:border-[#C8943E]" />
          </Field>

          <Field label="Совет от пекаря">
            <textarea value={data.tips || ""} onChange={(e) => update("tips", e.target.value)} rows={2} className="w-full border border-gray-200 px-4 py-2 text-sm focus:outline-none focus:border-[#C8943E]" />
          </Field>

          <Field label="Статус">
            <select value={data.status || "draft"} onChange={(e) => update("status", e.target.value)} className="w-full border border-gray-200 px-3 py-2 text-sm">
              <option value="draft">Черновик</option>
              <option value="published">Опубликован</option>
              <option value="archived">Архив</option>
            </select>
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
