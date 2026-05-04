"""Content Agent — generates Recipe / BlogArticle drafts via Claude API."""
from __future__ import annotations

import json
import re
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.base_executor import AgentExecutor
from app.agents.llm_client import LLMClient
from app.models.content_models import BlogArticle, Recipe
from app.models.models import AgentRole, Product


def slugify(text: str) -> str:
    transliterate = {
        "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo", "ж": "zh",
        "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o",
        "п": "p", "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f", "х": "h", "ц": "ts",
        "ч": "ch", "ш": "sh", "щ": "sch", "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu",
        "я": "ya",
    }
    out = "".join(transliterate.get(ch, ch) for ch in text.lower())
    out = re.sub(r"[^a-z0-9-]+", "-", out)
    return re.sub(r"-+", "-", out).strip("-")[:120]


class ContentAgent(AgentExecutor):
    role = AgentRole.CONTENT

    def __init__(self, db: AsyncSession, llm: Optional[LLMClient] = None) -> None:
        super().__init__(db)
        self.llm = llm or LLMClient()

    async def _run(
        self,
        *,
        task: str,
        target_type: str,
        target_id: Optional[UUID],
        context: dict[str, Any],
    ) -> dict[str, Any]:
        keyword = context.get("keyword") or task
        if target_type == "recipe":
            row = await self.generate_recipe(keyword=keyword, context=context)
            return {"type": "recipe", "id": str(row.id), "slug": row.slug, "title": row.title}
        if target_type == "blog_article":
            row = await self.generate_article(keyword=keyword, context=context)
            return {"type": "blog_article", "id": str(row.id), "slug": row.slug, "title": row.title}
        raise ValueError(f"Unsupported target_type for content_agent: {target_type}")

    async def _product_context(self) -> str:
        products = list(
            (await self.db.execute(select(Product).where(Product.is_deleted.is_(False))))
            .scalars()
            .all()
        )
        return json.dumps(
            [
                {
                    "name": p.name,
                    "slug": p.slug,
                    "short_description": p.short_description,
                    "price": p.price,
                }
                for p in products[:30]
            ],
            ensure_ascii=False,
        )

    # ── Recipe generation ─────────────────────────────────────────────
    async def generate_recipe(self, *, keyword: str, context: dict[str, Any]) -> Recipe:
        product_ctx = await self._product_context()
        system = (
            "Ты — контент-писатель для пекарни «Увинские кренделя» (с 1964 г., п. Ува, Удмуртия). "
            "Пиши тёплым, дружелюбным русским языком. Добавляй точные граммовки и тайминги. "
            "Включай КБЖУ на порцию. Никаких эмодзи. Возвращай строго JSON."
        )
        user = (
            f"Ключевое слово для SEO: {keyword}\n\n"
            "Сформируй рецепт в формате JSON со следующими ключами: "
            "title (string, 60-80 символов с ключевым словом), "
            "description (string, 140-160 символов), "
            "prep_time_minutes (int), cook_time_minutes (int), total_time_minutes (int), "
            "difficulty ('easy'|'medium'|'hard'), servings (int), "
            "ingredients (array of {name, amount, unit}), "
            "steps (array of {step, text}), "
            "nutrition ({kcal, protein, fat, carbs} per serving), "
            "tips (string)."
        )
        data = await self.llm.complete_json(
            system=system, user=user, cached_context=product_ctx, max_tokens=3000
        )

        title = (data.get("title") or keyword).strip()
        slug = slugify(title) or f"recipe-{slugify(keyword)}"
        # ensure slug is unique
        slug = await self._ensure_unique_slug(Recipe, slug)
        recipe = Recipe(
            slug=slug,
            title=title,
            description=data.get("description"),
            prep_time_minutes=data.get("prep_time_minutes"),
            cook_time_minutes=data.get("cook_time_minutes"),
            total_time_minutes=data.get("total_time_minutes"),
            difficulty=data.get("difficulty") or "easy",
            servings=data.get("servings") or 4,
            ingredients=data.get("ingredients") or [],
            steps=data.get("steps") or [],
            nutrition=data.get("nutrition") or {},
            tips=data.get("tips"),
            seo_keywords=[keyword],
            seo_meta={
                "title": title,
                "description": data.get("description"),
                "keywords": keyword,
            },
            status="draft",
            generated_by="claude",
            ai_prompt_used=user,
        )
        self.db.add(recipe)
        await self.db.flush()
        return recipe

    # ── Blog generation ────────────────────────────────────────────────
    async def generate_article(self, *, keyword: str, context: dict[str, Any]) -> BlogArticle:
        product_ctx = await self._product_context()
        system = (
            "Ты — эксперт по пекарскому контенту для бренда «Увинские кренделя». "
            "Пиши статьи 1500-2500 слов в тёплом и экспертном тоне на русском. "
            "Демонстрируй 60-летний опыт. Никаких эмодзи. Возвращай строго JSON."
        )
        user = (
            f"Ключевое слово для SEO: {keyword}\n\n"
            "Сформируй статью в формате JSON: "
            "title (string), excerpt (string, 140 chars), "
            "content (markdown 1500-2500 слов с подзаголовками ##), "
            "category (string), tags (array of strings), "
            "read_time_minutes (int)."
        )
        data = await self.llm.complete_json(
            system=system, user=user, cached_context=product_ctx, max_tokens=4000
        )

        title = (data.get("title") or keyword).strip()
        slug = slugify(title) or f"article-{slugify(keyword)}"
        slug = await self._ensure_unique_slug(BlogArticle, slug)
        article = BlogArticle(
            slug=slug,
            title=title,
            description=data.get("excerpt"),
            content=data.get("content") or "",
            excerpt=data.get("excerpt"),
            category=data.get("category") or "general",
            tags=data.get("tags") or [],
            seo_keywords=[keyword],
            seo_meta={
                "title": title,
                "description": data.get("excerpt"),
                "keywords": keyword,
            },
            read_time_minutes=data.get("read_time_minutes") or 5,
            status="draft",
            generated_by="claude",
            ai_prompt_used=user,
        )
        self.db.add(article)
        await self.db.flush()
        return article

    async def _ensure_unique_slug(self, model: Any, slug: str) -> str:
        existing = (
            await self.db.execute(select(model).where(model.slug == slug))
        ).scalar_one_or_none()
        if not existing:
            return slug
        # append numeric suffix until free
        for i in range(2, 100):
            candidate = f"{slug}-{i}"
            existing = (
                await self.db.execute(select(model).where(model.slug == candidate))
            ).scalar_one_or_none()
            if not existing:
                return candidate
        return f"{slug}-{int(__import__('time').time())}"
