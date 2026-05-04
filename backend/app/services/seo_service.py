"""SEO Service — Schema.org JSON-LD generation, on-page audit, redirects."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.models.content_models import BlogArticle, Recipe
from app.models.models import Page, Redirect, SeoAuditResult
from app.models.order_models import Order
from app.services.audit_service import AuditService

settings = get_settings()


# ── Schema.org generators ─────────────────────────────────────────────
def schema_organization(*, site_url: str) -> dict[str, Any]:
    return {
        "@context": "https://schema.org",
        "@type": "Bakery",
        "name": "Увинские кренделя",
        "legalName": "ООО «Увинский хлебозавод»",
        "url": site_url,
        "foundingDate": "1964",
        "image": f"{site_url}/logo.png",
        "address": {
            "@type": "PostalAddress",
            "addressLocality": "Ува",
            "addressRegion": "Удмуртская Республика",
            "addressCountry": "RU",
        },
        "telephone": "+7 (34130) 5-12-34",
        "priceRange": "₽₽",
        "servesCuisine": ["Russian", "Bakery"],
    }


def schema_breadcrumbs(items: list[dict[str, str]]) -> dict[str, Any]:
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": item["name"], "item": item["url"]}
            for i, item in enumerate(items)
        ],
    }


def schema_product(product: Any, *, site_url: str) -> dict[str, Any]:
    images = product.images or []
    image_urls = [img.get("url", "") for img in images if isinstance(img, dict)] or [
        f"{site_url}/logo.png"
    ]
    return {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": product.name,
        "description": product.short_description or product.description or "",
        "image": image_urls,
        "brand": {"@type": "Brand", "name": "Увинские кренделя"},
        "offers": {
            "@type": "Offer",
            "url": f"{site_url}/catalog/{product.slug}",
            "priceCurrency": product.currency or "RUB",
            "price": product.price,
            "availability": "https://schema.org/InStock"
            if product.in_stock
            else "https://schema.org/OutOfStock",
        },
    }


def schema_recipe(recipe: Any, *, site_url: str) -> dict[str, Any]:
    return {
        "@context": "https://schema.org",
        "@type": "Recipe",
        "name": recipe.title,
        "description": recipe.description or "",
        "image": recipe.featured_image_url or f"{site_url}/logo.png",
        "author": {"@type": "Organization", "name": "Увинские кренделя"},
        "datePublished": (recipe.published_at or recipe.created_at).isoformat()
        if recipe.published_at or recipe.created_at
        else None,
        "prepTime": f"PT{recipe.prep_time_minutes}M" if recipe.prep_time_minutes else None,
        "cookTime": f"PT{recipe.cook_time_minutes}M" if recipe.cook_time_minutes else None,
        "totalTime": f"PT{recipe.total_time_minutes}M" if recipe.total_time_minutes else None,
        "recipeYield": f"{recipe.servings} порций" if recipe.servings else None,
        "recipeIngredient": [
            f"{ing.get('amount', '')} {ing.get('unit', '')} {ing.get('name', '')}".strip()
            for ing in (recipe.ingredients or [])
            if isinstance(ing, dict)
        ],
        "recipeInstructions": [
            {"@type": "HowToStep", "text": step.get("text", "")}
            for step in (recipe.steps or [])
            if isinstance(step, dict)
        ],
        "nutrition": {
            "@type": "NutritionInformation",
            "calories": f"{recipe.nutrition.get('kcal')} kcal" if recipe.nutrition else None,
            "proteinContent": f"{recipe.nutrition.get('protein')}g" if recipe.nutrition else None,
            "fatContent": f"{recipe.nutrition.get('fat')}g" if recipe.nutrition else None,
            "carbohydrateContent": f"{recipe.nutrition.get('carbs')}g" if recipe.nutrition else None,
        }
        if recipe.nutrition
        else None,
    }


def schema_article(article: Any, *, site_url: str) -> dict[str, Any]:
    return {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": article.title,
        "description": article.description or article.excerpt or "",
        "image": article.featured_image_url or f"{site_url}/logo.png",
        "author": {"@type": "Organization", "name": "Увинские кренделя"},
        "publisher": {
            "@type": "Organization",
            "name": "Увинские кренделя",
            "logo": {"@type": "ImageObject", "url": f"{site_url}/logo.png"},
        },
        "datePublished": (article.published_at or article.created_at).isoformat()
        if article.published_at or article.created_at
        else None,
        "dateModified": article.updated_at.isoformat() if article.updated_at else None,
    }


def schema_faq(items: list[dict[str, str]]) -> dict[str, Any]:
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q["question"],
                "acceptedAnswer": {"@type": "Answer", "text": q["answer"]},
            }
            for q in items
        ],
    }


# ── Service ───────────────────────────────────────────────────────────
class SeoService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # ── Redirects ──────────────────────────────────────────────────────
    async def list_redirects(self, *, active_only: bool = False) -> list[Redirect]:
        stmt = select(Redirect)
        if active_only:
            stmt = stmt.where(Redirect.is_active.is_(True))
        return list((await self.db.execute(stmt.order_by(Redirect.source_path))).scalars().all())

    async def get_redirect(self, redirect_id: UUID) -> Optional[Redirect]:
        return (
            await self.db.execute(select(Redirect).where(Redirect.id == redirect_id))
        ).scalar_one_or_none()

    async def lookup_redirect(self, source: str) -> Optional[Redirect]:
        stmt = select(Redirect).where(Redirect.source_path == source, Redirect.is_active.is_(True))
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def upsert_redirect(self, data: dict, *, actor: str) -> Redirect:
        existing = (
            await self.db.execute(
                select(Redirect).where(Redirect.source_path == data["source_path"])
            )
        ).scalar_one_or_none()
        if existing:
            for k, v in data.items():
                setattr(existing, k, v)
            await self.db.flush()
            await AuditService(self.db).log(
                actor=actor,
                action="redirect.updated",
                entity_type="redirect",
                entity_id=existing.id,
            )
            return existing
        row = Redirect(**data)
        self.db.add(row)
        await self.db.flush()
        await AuditService(self.db).log(
            actor=actor, action="redirect.created", entity_type="redirect", entity_id=row.id
        )
        return row

    async def delete_redirect(self, redirect_id: UUID, *, actor: str) -> bool:
        row = await self.get_redirect(redirect_id)
        if not row:
            return False
        await self.db.delete(row)
        await self.db.flush()
        await AuditService(self.db).log(
            actor=actor, action="redirect.deleted", entity_type="redirect", entity_id=redirect_id
        )
        return True

    # ── Schema.org dispatch ───────────────────────────────────────────
    @staticmethod
    def schemas_for_homepage(*, site_url: str) -> list[dict[str, Any]]:
        return [schema_organization(site_url=site_url)]

    @staticmethod
    def schemas_for_product(product: Any, *, site_url: str) -> list[dict[str, Any]]:
        return [
            schema_product(product, site_url=site_url),
            schema_breadcrumbs(
                [
                    {"name": "Главная", "url": f"{site_url}/"},
                    {"name": "Каталог", "url": f"{site_url}/catalog"},
                    {"name": product.name, "url": f"{site_url}/catalog/{product.slug}"},
                ]
            ),
        ]

    @staticmethod
    def schemas_for_recipe(recipe: Any, *, site_url: str) -> list[dict[str, Any]]:
        return [
            schema_recipe(recipe, site_url=site_url),
            schema_breadcrumbs(
                [
                    {"name": "Главная", "url": f"{site_url}/"},
                    {"name": "Рецепты", "url": f"{site_url}/recipes"},
                    {"name": recipe.title, "url": f"{site_url}/recipes/{recipe.slug}"},
                ]
            ),
        ]

    @staticmethod
    def schemas_for_article(article: Any, *, site_url: str) -> list[dict[str, Any]]:
        return [
            schema_article(article, site_url=site_url),
            schema_breadcrumbs(
                [
                    {"name": "Главная", "url": f"{site_url}/"},
                    {"name": "Блог", "url": f"{site_url}/blog"},
                    {"name": article.title, "url": f"{site_url}/blog/{article.slug}"},
                ]
            ),
        ]

    # ── On-page audit ──────────────────────────────────────────────────
    async def audit_page(self, page_id: UUID) -> Optional[SeoAuditResult]:
        page = (
            await self.db.execute(select(Page).where(Page.id == page_id, Page.is_deleted.is_(False)))
        ).scalar_one_or_none()
        if not page:
            return None

        seo = page.seo_meta or {}
        title = seo.get("title") or page.title or ""
        description = seo.get("description") or page.description or ""
        keyword = seo.get("keywords") or ""

        results: dict[str, Any] = {}
        recommendations: list[str] = []

        title_len = len(title)
        results["title_length"] = title_len
        if title_len < 30:
            recommendations.append(f"Title слишком короткий ({title_len}), нужно 50-70 символов")
        elif title_len > 70:
            recommendations.append(f"Title слишком длинный ({title_len}), сократите до 70")

        desc_len = len(description)
        results["description_length"] = desc_len
        if desc_len < 70:
            recommendations.append(
                f"Description слишком короткое ({desc_len}), нужно 140-160 символов"
            )
        elif desc_len > 200:
            recommendations.append(
                f"Description слишком длинное ({desc_len}), сократите до 160"
            )

        results["has_keyword"] = bool(keyword)
        if keyword and isinstance(keyword, str):
            kw_lower = keyword.lower()
            results["keyword_in_title"] = kw_lower in title.lower()
            results["keyword_in_description"] = kw_lower in description.lower()
            if not results["keyword_in_title"]:
                recommendations.append(f"Ключевое слово '{keyword}' отсутствует в title")
            if not results["keyword_in_description"]:
                recommendations.append(f"Ключевое слово '{keyword}' отсутствует в description")

        results["status"] = page.status.value if hasattr(page.status, "value") else page.status
        results["is_published"] = results["status"] == "published"
        if not results["is_published"]:
            recommendations.append("Страница не опубликована — не индексируется")

        # Score: each missing field/recommendation -1
        score = max(0.0, 100.0 - len(recommendations) * 15)
        results["score"] = score

        audit = SeoAuditResult(
            page_id=page_id,
            audit_type="on_page",
            score=score,
            results=results,
            recommendations=recommendations,
        )
        self.db.add(audit)
        await self.db.flush()
        return audit

    async def latest_audit(self, page_id: UUID) -> Optional[SeoAuditResult]:
        stmt = (
            select(SeoAuditResult)
            .where(SeoAuditResult.page_id == page_id)
            .order_by(desc(SeoAuditResult.created_at))
            .limit(1)
        )
        return (await self.db.execute(stmt)).scalar_one_or_none()

    # ── Sitemap data ──────────────────────────────────────────────────
    async def sitemap_data(self) -> dict[str, list[dict[str, Any]]]:
        from app.models.models import Product

        pages = list(
            (
                await self.db.execute(
                    select(Page).where(Page.is_deleted.is_(False), Page.status == "published")
                )
            )
            .scalars()
            .all()
        )
        products = list(
            (
                await self.db.execute(
                    select(Product).where(Product.is_deleted.is_(False))
                )
            )
            .scalars()
            .all()
        )
        recipes = list(
            (
                await self.db.execute(
                    select(Recipe).where(
                        Recipe.is_deleted.is_(False), Recipe.status == "published"
                    )
                )
            )
            .scalars()
            .all()
        )
        articles = list(
            (
                await self.db.execute(
                    select(BlogArticle).where(
                        BlogArticle.is_deleted.is_(False), BlogArticle.status == "published"
                    )
                )
            )
            .scalars()
            .all()
        )
        return {
            "pages": [
                {"slug": p.slug, "updated_at": p.updated_at.isoformat() if p.updated_at else None}
                for p in pages
            ],
            "products": [
                {"slug": p.slug, "updated_at": p.updated_at.isoformat() if p.updated_at else None}
                for p in products
            ],
            "recipes": [
                {"slug": r.slug, "updated_at": r.updated_at.isoformat() if r.updated_at else None}
                for r in recipes
            ],
            "articles": [
                {"slug": a.slug, "updated_at": a.updated_at.isoformat() if a.updated_at else None}
                for a in articles
            ],
        }
