"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/lib/stores/auth";

export default function AdminLogin() {
  const router = useRouter();
  const { login } = useAuthStore();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault(); setError(""); setLoading(true);
    try { await login(email, password); router.push("/admin"); }
    catch (err: any) { setError(err.message || "Ошибка входа"); }
    setLoading(false);
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-[#F6F3EF] px-4">
      <div className="w-full max-w-sm">
        <div className="text-center mb-10">
          <img src="/logo.png" alt="Logo" className="h-16 mx-auto mb-4" />
          <p className="text-xs tracking-[2px] uppercase text-gray-400 font-semibold">Панель управления</p>
        </div>
        <form onSubmit={handleSubmit} className="bg-white border border-gray-100 p-8 space-y-5">
          <div>
            <label className="block text-xs font-semibold tracking-wider uppercase text-gray-400 mb-2">Email</label>
            <input type="email" value={email} onChange={e=>setEmail(e.target.value)} required autoFocus
              placeholder="admin@uva-hleb.ru" className="w-full px-4 py-3 border border-gray-200 text-sm focus:border-[#C8943E] outline-none transition-colors" />
          </div>
          <div>
            <label className="block text-xs font-semibold tracking-wider uppercase text-gray-400 mb-2">Пароль</label>
            <input type="password" value={password} onChange={e=>setPassword(e.target.value)} required
              className="w-full px-4 py-3 border border-gray-200 text-sm focus:border-[#C8943E] outline-none transition-colors" />
          </div>
          {error && <div className="p-3 bg-red-50 border border-red-200 text-sm text-red-700">{error}</div>}
          <button type="submit" disabled={loading}
            className="w-full py-3 bg-[#C8943E] text-white text-xs font-semibold tracking-[2px] uppercase hover:bg-[#D4A854] transition-colors disabled:opacity-50">
            {loading ? "Вход..." : "Войти"}
          </button>
        </form>
        <p className="text-xs text-center text-gray-400 mt-6 font-light">admin@uva-hleb.ru / admin123</p>
      </div>
    </div>
  );
}
