"use client";
import { create } from "zustand";
const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

interface AuthState {
  user: { id: string; email: string; name: string; role: string } | null;
  token: string | null;
  isAuthenticated: boolean;
  loading: boolean;
  login: (email: string, password: string) => Promise<boolean>;
  logout: () => void;
  checkAuth: () => Promise<boolean>;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null, token: null, isAuthenticated: false, loading: true,

  login: async (email, password) => {
    const res = await fetch(`${API}/auth/login`, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
    if (!res.ok) { const e = await res.json().catch(() => ({})); throw new Error(e.detail || "Ошибка входа"); }
    const data = await res.json();
    localStorage.setItem("admin_token", data.access_token);
    localStorage.setItem("admin_refresh", data.refresh_token);
    set({ user: data.user, token: data.access_token, isAuthenticated: true, loading: false });
    return true;
  },

  logout: () => {
    localStorage.removeItem("admin_token");
    localStorage.removeItem("admin_refresh");
    set({ user: null, token: null, isAuthenticated: false, loading: false });
  },

  checkAuth: async () => {
    if (typeof window === "undefined") { set({ loading: false }); return false; }
    const token = localStorage.getItem("admin_token");
    if (!token) { set({ loading: false, isAuthenticated: false }); return false; }
    try {
      const payload = JSON.parse(atob(token.split(".")[1]));
      if (Date.now() < payload.exp * 1000) {
        set({ user: { id: payload.sub, email: payload.email, name: payload.name, role: payload.role },
              token, isAuthenticated: true, loading: false });
        return true;
      }
    } catch {}
    localStorage.removeItem("admin_token");
    set({ isAuthenticated: false, loading: false });
    return false;
  },
}));
