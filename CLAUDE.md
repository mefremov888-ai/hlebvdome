# Увинские кренделя — AI-Native Bakery Platform v2.0

## Quick Start
```bash
cp .env.example .env && docker-compose up -d
docker-compose exec backend python -m app.seed
# Site: localhost:3000 | Admin: localhost:3000/admin/login (admin@uva-hleb.ru / admin123)
```

## 1. Brand Identity
- **Company**: ООО «Увинский хлебозавод», бренд «Увинские кренделя», 1964, п. Ува, Удмуртия
- **Colors**: Orange #F39517/#FBAA3D, Green #517F00/#6DAC00, Dark #1A1A1A
- **Fonts**: Playfair Display (headings) + Nunito (body) via Google Fonts
- **Logo**: PNG with transparent bg at /public/logo.png — DO NOT modify
- **Tone**: Warm, friendly, premium but accessible. NO emojis. Rounded corners, soft shadows.

## 2. Site Map (27 indexed pages)

```
/                           Homepage (41 sections, see Section 5)
/catalog                    Product catalog + category filters
/catalog/[slug]             Product detail (photo, desc, KBZHU, price)
/recipes                    Recipe listing
/recipes/[slug]             Recipe detail (Schema.org Recipe)
/blog                       Blog listing
/blog/[slug]                Article (Schema.org Article)
/seasonal/[slug]            Seasonal pages (auto-activate by date)
/about                      About the bakery
/about/production           Production photo tour
/about/ingredients          Our ingredients
/about/quality              Quality control
/contacts                   Contacts + map + form
/business                   For business (conditions, price list, manager)
/vacancies                  Vacancies (3 positions + application form)
/faq                        FAQ (Schema.org FAQPage)
/checkout                   Order checkout
/track                      Order tracking
/privacy                    Privacy policy (152-FZ)
/terms                      User agreement
/offer                      Public offer (437 GK RF)
/sitemap.xml                Auto-generated
/robots.txt                 Configured
```

## 3. AI Content Agent

### Content Generation Flow
1. Admin clicks "Generate" in Content panel
2. Agent reads product catalog + semantic core from DB
3. Generates draft with SEO keywords embedded
4. Saved as draft → Admin reviews → Publishes
5. Published = own URL + sitemap entry + Schema.org

### Recipe Agent Prompt
```
You are a content writer for "Увинские кренделя" (est. 1964, Ува, Удмуртия).
Write a recipe that: features our products, has precise measurements/timings,
is warm friendly Russian, targets the SEO keyword, includes КБЖУ per serving.
Context: {product_catalog_json}
Target keyword: {keyword}
```

### Blog Agent Prompt  
```
You are a content expert for "Увинские кренделя".
Write 1500-2500 word article: demonstrate 60-year expertise, 
link to products naturally, target SEO keyword, include 2-3 internal links.
Target keyword: {keyword}
Related products: {products_json}
```

### Content Models (add to models/)
- Recipe: slug, title, prep/cook time, difficulty, servings, ingredients (JSONB), steps (JSONB), nutrition (JSONB), related_product_ids, seo_keywords, status, generated_by
- BlogArticle: slug, title, content (markdown), category, tags, related_product_ids, related_recipe_ids, seo_keywords, read_time, status, generated_by
- SeasonalPage: slug, title, content, season, active_from/until, related_product_ids, cta_text/url, status

### Seed Content (generate via AI at seed time)
8 recipes: домашний хлеб, заварные пряники, кекс с изюмом, круассаны, батон, печенье, рулет, корзиночки
8 articles: полезный хлеб, состав, хранение, закваска vs дрожжи, КБЖУ таблица, история Удмуртии, факты о пряниках, выбор хлеба
5 seasonal: куличи, пряничный домик, масленица, 1 сентября, 8 марта

## 4. SEO Per Page Type

| Page | Schema.org | Priority |
|------|-----------|----------|
| Homepage | Bakery + BreadcrumbList + WebSite + AggregateRating | Highest |
| Product | Product + Offer + BreadcrumbList | High |
| Recipe | Recipe + BreadcrumbList | High |
| Article | Article + BreadcrumbList | Medium |
| FAQ | FAQPage + BreadcrumbList | Medium |
| Vacancy | JobPosting | Medium |
| All | BreadcrumbList, canonical, OG, Twitter | Always |

Every page MUST have: unique title, meta description, canonical, OG tags, Schema.org JSON-LD, breadcrumbs, lang=ru.

## 5. Homepage Structure (41 elements)

Design reference: uvinskie-v6.html (approved preview)

1. Info bar "Свежая выпечка от 07:00" 2. Gold line 3. Header (logo+nav+socials+phone+cart) 4. Burger menu 5. Hero+CTA 6. Categories 7. UTP strip 8. New arrivals 9. Catalog 8 products+KBZHU 10. Features 4 cards 11. Delivery+Payment 3 cards 12. Shelf life strip 13. Partners 6 logos 14. Certificates 4 cards 15. Recipes 3 cards 16. Blog 7 articles 17. Seasonal promo 18. Calculator 19. Hours 20. About/1964 21. Gallery 4 photos 22. Video tour 23. Reviews 3+responses 24. Review links 25. Locations+maps 26. Yandex Map 27. For Business+manager 28. Vacancies 3 29. Newsletter 30. Guarantees 31. Contact form 32. CTA 33. Footer 34. Cookie banner 35. Callback modal 36. Vacancy modal 37. Product modal 38. Legal modals 39. Scroll-top 40. FAB+socials 41. Sticky mobile bar

## 6. Backend (existing, implemented)

Stack: FastAPI + SQLAlchemy 2.0 async + PostgreSQL 16 + Redis
- 28 DB models in 4 files + 3 new content models
- 19 API endpoint modules (stubs) + 4 new content endpoints
- JWT auth (AuthService), seed script
- Docker Compose (postgres + redis + backend + frontend + nginx)

## 7. Legal (all implemented in HTML)

5 documents as modal windows: Privacy (152-FZ), Terms, Offer (437 GK), Cookie Policy, PD Consent
All forms have consent checkboxes. Footer: INN 1821003456, OGRN 1021800000123 (replace with real).

## 8. Bootstrap for Claude Code

Step 1: `Add Recipe, BlogArticle, SeasonalPage models. Implement all backend services.`
Step 2: `Implement content_agent.py. Generate 8 recipes + 8 articles as seed.`  
Step 3: `Build all 27 frontend pages. Use uvinskie-v6.html as design reference.`
Step 4: `Add Schema.org to every page type. Implement sitemap.ts + robots.ts.`
Step 5: `docker-compose up, seed, test all pages, verify SEO with Lighthouse.`
