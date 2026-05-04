const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

function getAuthHeaders(): Record<string, string> {
  if (typeof window === "undefined") return {};
  const token = localStorage.getItem("admin_token");
  return token ? { Authorization: `Bearer ${token}` } : { "X-Actor": "admin" };
}

async function request<T>(path: string, opts: RequestInit = {}, auth = true): Promise<T> {
  const isForm = opts.body instanceof FormData;
  const baseHeaders: Record<string, string> = isForm ? {} : { "Content-Type": "application/json" };
  const res = await fetch(`${API}${path}`, {
    ...opts,
    headers: { ...baseHeaders, ...(auth ? getAuthHeaders() : {}), ...(opts.headers as Record<string, string> || {}) },
  });
  if (res.status === 401 && auth && typeof window !== "undefined") {
    localStorage.removeItem("admin_token");
    if (window.location.pathname.startsWith("/admin") && !window.location.pathname.includes("/login"))
      window.location.href = "/admin/login";
  }
  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(body.detail || res.statusText);
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

function pub<T>(path: string, opts?: RequestInit) { return request<T>(path, opts, false); }

export const pagesApi = {
  list: (p?: { limit?: number }) => request<any>(`/pages?limit=${p?.limit || 50}`),
  get: (id: string) => request<any>(`/pages/${id}`),
  create: (d: any) => request<any>("/pages", { method: "POST", body: JSON.stringify(d) }),
  update: (id: string, d: any) => request<any>(`/pages/${id}`, { method: "PATCH", body: JSON.stringify(d) }),
  delete: (id: string) => request<void>(`/pages/${id}`, { method: "DELETE" }),
  publish: (id: string) => request<any>(`/pages/${id}/publish`, { method: "POST" }),
  versions: (id: string) => request<any>(`/pages/${id}/versions`),
};

export const productsApi = {
  catalog: (p?: { category?: string; featured?: boolean; limit?: number }) => {
    const qs = new URLSearchParams();
    if (p?.category) qs.set("category", p.category);
    if (p?.featured) qs.set("featured", "true");
    qs.set("limit", String(p?.limit || 24));
    return pub<any>(`/products/catalog?${qs}`);
  },
  detail: (slug: string) => pub<any>(`/products/catalog/${slug}`),
  categories: () => pub<any>("/products/categories"),
  list: (p?: any) => request<any>(`/products?limit=${p?.limit || 50}`),
  create: (d: any) => request<any>("/products", { method: "POST", body: JSON.stringify(d) }),
  update: (id: string, d: any) => request<any>(`/products/${id}`, { method: "PATCH", body: JSON.stringify(d) }),
  delete: (id: string) => request<void>(`/products/${id}`, { method: "DELETE" }),
};

export const ordersApi = {
  createCart: () => pub<any>("/orders/cart", { method: "POST", body: JSON.stringify({}) }),
  getCart: (id: string) => pub<any>(`/orders/cart/${id}`),
  addItem: (cartId: string, productId: string, qty: number) =>
    pub<any>(`/orders/cart/${cartId}/items`, { method: "POST", body: JSON.stringify({ product_id: productId, quantity: qty }) }),
  updateItem: (cartId: string, productId: string, qty: number) =>
    pub<any>(`/orders/cart/${cartId}/items/${productId}`, { method: "PATCH", body: JSON.stringify({ quantity: qty }) }),
  checkout: (cartId: string, d: any) =>
    pub<any>(`/orders/cart/${cartId}/checkout`, { method: "POST", body: JSON.stringify(d) }),
  track: (num: string) => pub<any>(`/orders/track/${num}`),
  locations: () => pub<any>("/orders/locations"),
  list: (p?: { status?: string }) => request<any>(`/orders${p?.status ? `?status=${p.status}` : ""}`),
  updateStatus: (id: string, status: string) =>
    request<any>(`/orders/${id}/status`, { method: "PATCH", body: JSON.stringify({ status }) }),
};

export const leadsApi = {
  submit: (d: any) => pub<any>("/leads/submit", { method: "POST", body: JSON.stringify(d) }),
  list: (p?: { limit?: number; status?: string; search?: string }) => {
    const qs = new URLSearchParams();
    qs.set("limit", String(p?.limit || 50));
    if (p?.status) qs.set("status", p.status);
    if (p?.search) qs.set("search", p.search);
    return request<any>(`/leads?${qs}`);
  },
  get: (id: string) => request<any>(`/leads/${id}`),
  updateStatus: (id: string, status: string) =>
    request<any>(`/leads/${id}/status`, { method: "PATCH", body: JSON.stringify({ status }) }),
  delete: (id: string) => request<void>(`/leads/${id}`, { method: "DELETE" }),
  forms: () => pub<any>("/leads/forms"),
};

export const contentApi = {
  recipes: {
    public: (p?: { difficulty?: string; search?: string; limit?: number; offset?: number }) => {
      const qs = new URLSearchParams();
      if (p?.difficulty) qs.set("difficulty", p.difficulty);
      if (p?.search) qs.set("search", p.search);
      qs.set("limit", String(p?.limit || 24));
      qs.set("offset", String(p?.offset || 0));
      return pub<any>(`/content/recipes/public?${qs}`);
    },
    detail: (slug: string) => pub<any>(`/content/recipes/public/${slug}`),
    list: (p?: { status?: string; limit?: number }) => {
      const qs = new URLSearchParams();
      if (p?.status) qs.set("status", p.status);
      qs.set("limit", String(p?.limit || 50));
      return request<any>(`/content/recipes?${qs}`);
    },
    create: (d: any) => request<any>("/content/recipes", { method: "POST", body: JSON.stringify(d) }),
    update: (id: string, d: any) =>
      request<any>(`/content/recipes/${id}`, { method: "PATCH", body: JSON.stringify(d) }),
    delete: (id: string) => request<void>(`/content/recipes/${id}`, { method: "DELETE" }),
  },
  blog: {
    public: (p?: { category?: string; tag?: string; search?: string; limit?: number; offset?: number }) => {
      const qs = new URLSearchParams();
      if (p?.category) qs.set("category", p.category);
      if (p?.tag) qs.set("tag", p.tag);
      if (p?.search) qs.set("search", p.search);
      qs.set("limit", String(p?.limit || 24));
      qs.set("offset", String(p?.offset || 0));
      return pub<any>(`/content/blog/public?${qs}`);
    },
    detail: (slug: string) => pub<any>(`/content/blog/public/${slug}`),
    list: (p?: { status?: string; category?: string; limit?: number }) => {
      const qs = new URLSearchParams();
      if (p?.status) qs.set("status", p.status);
      if (p?.category) qs.set("category", p.category);
      qs.set("limit", String(p?.limit || 50));
      return request<any>(`/content/blog?${qs}`);
    },
    create: (d: any) => request<any>("/content/blog", { method: "POST", body: JSON.stringify(d) }),
    update: (id: string, d: any) =>
      request<any>(`/content/blog/${id}`, { method: "PATCH", body: JSON.stringify(d) }),
    delete: (id: string) => request<void>(`/content/blog/${id}`, { method: "DELETE" }),
  },
  seasonal: {
    public: () => pub<any>("/content/seasonal/public"),
    detail: (slug: string) => pub<any>(`/content/seasonal/public/${slug}`),
    list: (p?: { status?: string }) =>
      request<any>(`/content/seasonal${p?.status ? `?status=${p.status}` : ""}`),
    create: (d: any) => request<any>("/content/seasonal", { method: "POST", body: JSON.stringify(d) }),
    update: (id: string, d: any) =>
      request<any>(`/content/seasonal/${id}`, { method: "PATCH", body: JSON.stringify(d) }),
    delete: (id: string) => request<void>(`/content/seasonal/${id}`, { method: "DELETE" }),
  },
  faq: {
    public: (category?: string) =>
      pub<any>(`/content/faq/public${category ? `?category=${category}` : ""}`),
    create: (d: any) => request<any>("/content/faq", { method: "POST", body: JSON.stringify(d) }),
    update: (id: string, d: any) =>
      request<any>(`/content/faq/${id}`, { method: "PATCH", body: JSON.stringify(d) }),
    delete: (id: string) => request<void>(`/content/faq/${id}`, { method: "DELETE" }),
  },
};

export const settingsApi = {
  public: () => pub<any>("/settings/public"),
  list: (category?: string) =>
    request<any>(`/settings${category ? `?category=${category}` : ""}`),
  get: (key: string) => request<any>(`/settings/${key}`),
  upsert: (key: string, d: { value: any; category?: string; description?: string }) =>
    request<any>(`/settings/${key}`, { method: "PUT", body: JSON.stringify(d) }),
};

export const seoApi = {
  schemas: (page_type: string, slug?: string, request_url?: string) => {
    const qs = request_url ? `?request_url=${encodeURIComponent(request_url)}` : "";
    return pub<any>(`/seo/schemas${qs}`, {
      method: "POST",
      body: JSON.stringify({ page_type, slug }),
    });
  },
  sitemapData: () => pub<any>("/seo/sitemap-data"),
  audit: (pageId: string) =>
    request<any>(`/seo/audit/${pageId}`, { method: "POST" }),
  latestAudit: (pageId: string) => request<any>(`/seo/audit/${pageId}/latest`),
  redirects: {
    list: () => request<any>("/seo/redirects"),
    create: (d: any) => request<any>("/seo/redirects", { method: "POST", body: JSON.stringify(d) }),
    delete: (id: string) => request<void>(`/seo/redirects/${id}`, { method: "DELETE" }),
    lookup: (source: string) => pub<any>(`/seo/redirects/lookup?source=${encodeURIComponent(source)}`),
  },
};

export const keywordsApi = {
  list: (p?: { search?: string; intent?: string; limit?: number }) => {
    const qs = new URLSearchParams();
    if (p?.search) qs.set("search", p.search);
    if (p?.intent) qs.set("intent", p.intent);
    qs.set("limit", String(p?.limit || 50));
    return request<any>(`/seo/keywords?${qs}`);
  },
  create: (d: any) => request<any>("/seo/keywords", { method: "POST", body: JSON.stringify(d) }),
  update: (id: string, d: any) =>
    request<any>(`/seo/keywords/${id}`, { method: "PATCH", body: JSON.stringify(d) }),
  delete: (id: string) => request<void>(`/seo/keywords/${id}`, { method: "DELETE" }),
  bulkImport: (items: any[]) =>
    request<any>("/seo/keywords/bulk-import", { method: "POST", body: JSON.stringify({ items }) }),
  clusters: () => request<any>("/seo/keywords/clusters/all"),
  autoCluster: () => request<any>("/seo/keywords/clusters/auto", { method: "POST" }),
};

export const campaignsApi = {
  list: () => request<any>("/campaigns"),
  get: (id: string) => request<any>(`/campaigns/${id}`),
  create: (d: any) => request<any>("/campaigns", { method: "POST", body: JSON.stringify(d) }),
  update: (id: string, d: any) =>
    request<any>(`/campaigns/${id}`, { method: "PATCH", body: JSON.stringify(d) }),
  delete: (id: string) => request<void>(`/campaigns/${id}`, { method: "DELETE" }),
  metrics: (id: string) => request<any>(`/campaigns/${id}/metrics`),
};

export const trackingApi = {
  event: (d: { event_name: string; session_id?: string; page_id?: string; payload?: any }) =>
    pub<any>("/tracking/event", { method: "POST", body: JSON.stringify(d) }),
  list: (p?: { event_name?: string; since_hours?: number }) => {
    const qs = new URLSearchParams();
    if (p?.event_name) qs.set("event_name", p.event_name);
    if (p?.since_hours) qs.set("since_hours", String(p.since_hours));
    return request<any>(`/tracking?${qs}`);
  },
  summary: (since_hours = 24) =>
    request<any>(`/tracking/summary?since_hours=${since_hours}`),
};

export const auditApi = {
  list: (p?: { entity_type?: string; entity_id?: string; action?: string; limit?: number }) => {
    const qs = new URLSearchParams();
    if (p?.entity_type) qs.set("entity_type", p.entity_type);
    if (p?.entity_id) qs.set("entity_id", p.entity_id);
    if (p?.action) qs.set("action", p.action);
    qs.set("limit", String(p?.limit || 50));
    return request<any>(`/audit?${qs}`);
  },
};

export const agentsApi = {
  run: (d: { agent: string; target_type: string; task: string; target_id?: string; context?: any }) =>
    request<any>("/agents/run", { method: "POST", body: JSON.stringify(d) }),
  list: (p?: { role?: string; status?: string; limit?: number }) => {
    const qs = new URLSearchParams();
    if (p?.role) qs.set("role", p.role);
    if (p?.status) qs.set("status", p.status);
    qs.set("limit", String(p?.limit || 50));
    return request<any>(`/agents?${qs}`);
  },
  get: (id: string) => request<any>(`/agents/${id}`),
};

export const uploadsApi = {
  image: (file: File) => {
    const fd = new FormData();
    fd.append("file", file);
    return request<any>("/uploads/image", { method: "POST", body: fd });
  },
};

export const publicApi = {
  render: (slug: string) => pub<any>(`/public/render?slug=${encodeURIComponent(slug)}`),
};
