import { MetadataRoute } from "next";

const API = process.env.NEXT_PUBLIC_API_URL || "http://backend:8000/api/v1";
const BASE = process.env.NEXT_PUBLIC_SITE_URL || "https://uva-hleb.ru";

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const staticPages: MetadataRoute.Sitemap = [
    { url: `${BASE}/`, lastModified: new Date(), changeFrequency: "daily", priority: 1 },
    { url: `${BASE}/catalog`, lastModified: new Date(), changeFrequency: "daily", priority: 0.9 },
    { url: `${BASE}/recipes`, lastModified: new Date(), changeFrequency: "weekly", priority: 0.8 },
    { url: `${BASE}/blog`, lastModified: new Date(), changeFrequency: "weekly", priority: 0.8 },
    { url: `${BASE}/about`, lastModified: new Date(), changeFrequency: "monthly", priority: 0.7 },
    { url: `${BASE}/contacts`, lastModified: new Date(), changeFrequency: "monthly", priority: 0.7 },
    { url: `${BASE}/business`, lastModified: new Date(), changeFrequency: "monthly", priority: 0.6 },
    { url: `${BASE}/vacancies`, lastModified: new Date(), changeFrequency: "monthly", priority: 0.5 },
    { url: `${BASE}/faq`, lastModified: new Date(), changeFrequency: "monthly", priority: 0.5 },
  ];

  let dynamicPages: MetadataRoute.Sitemap = [];
  try {
    const data = await fetch(`${API}/seo/sitemap-data`, { next: { revalidate: 3600 } })
      .then((r) => (r.ok ? r.json() : null))
      .catch(() => null);

    if (data) {
      dynamicPages = [
        ...(data.products || []).map((p: any) => ({
          url: `${BASE}/catalog/${p.slug}`,
          lastModified: p.updated_at ? new Date(p.updated_at) : new Date(),
          changeFrequency: "weekly" as const,
          priority: 0.7,
        })),
        ...(data.recipes || []).map((r: any) => ({
          url: `${BASE}/recipes/${r.slug}`,
          lastModified: r.updated_at ? new Date(r.updated_at) : new Date(),
          changeFrequency: "monthly" as const,
          priority: 0.8,
        })),
        ...(data.articles || []).map((a: any) => ({
          url: `${BASE}/blog/${a.slug}`,
          lastModified: a.updated_at ? new Date(a.updated_at) : new Date(),
          changeFrequency: "monthly" as const,
          priority: 0.7,
        })),
        ...(data.pages || [])
          .filter((p: any) => !["", "/", "home"].includes(p.slug))
          .map((p: any) => ({
            url: `${BASE}${p.slug.startsWith("/") ? p.slug : "/" + p.slug}`,
            lastModified: p.updated_at ? new Date(p.updated_at) : new Date(),
            changeFrequency: "monthly" as const,
            priority: 0.6,
          })),
      ];
    }
  } catch {
    /* swallow — sitemap should not block build on backend hiccup */
  }

  return [...staticPages, ...dynamicPages];
}
