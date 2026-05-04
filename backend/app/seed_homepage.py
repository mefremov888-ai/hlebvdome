"""Idempotently rebuild the homepage sections.

Useful when the homepage section schema changes — drops every section attached
to the page with slug '/' and re-creates them with the latest seed payload.
Run with: ``python -m app.seed_homepage`` from inside the backend container or
the local venv.
"""
from __future__ import annotations

import asyncio

from sqlalchemy import delete, select

from app.core.database import async_session_factory
from app.models.models import Page, PageStatus, Section, SectionType


HOME_SECTIONS: list[tuple[SectionType, dict]] = [
    (SectionType.HEADER, {
        "logo_url": "/logo.png",
        "nav_items": [
            {"label": "Каталог", "url": "/catalog"},
            {"label": "О заводе", "url": "/about"},
            {"label": "Магазины", "url": "/contacts"},
            {"label": "Оптовикам", "url": "/wholesale"},
        ],
    }),
    (SectionType.HERO, {
        "headline": "Хлеб, который помнит вкус настоящего",
        "subheadline": "Более 80 видов хлебобулочных и кондитерских изделий",
        "button_text": "Каталог продукции",
        "button_url": "/catalog",
    }),
    (SectionType.PRODUCT_GRID, {
        "headline": "Наша продукция",
        "source": "featured",
        "max_items": 8,
        "columns": 4,
    }),
    (SectionType.IMAGE_BLOCK, {
        "headline": "Наше производство",
        "images": [
            {"url": "/photos/production-1.jpg", "alt": "Цех выпечки"},
            {"url": "/photos/production-2.jpg", "alt": "Замес теста"},
            {"url": "/photos/production-3.jpg", "alt": "Печи"},
            {"url": "/photos/production-4.jpg", "alt": "Готовая продукция"},
        ],
        "caption": "Современное оборудование, традиционные рецепты",
    }),
    (SectionType.TESTIMONIALS, {
        "headline": "Что говорят покупатели",
        "items": [
            {
                "quote": "Хлеб как в детстве — настоящий, без ничего лишнего. Беру каждую неделю.",
                "author": "Ирина М.",
                "role": "п. Ува",
            },
            {
                "quote": "Заказывали для кафе — поставки точно в срок, качество стабильное от партии к партии.",
                "author": "Алексей П.",
                "role": "кафе «Уют», г. Можга",
            },
            {
                "quote": "Пряники медовые — лучшие в Удмуртии, проверено лично. Подарочные коробки разлетаются.",
                "author": "Светлана К.",
                "role": "г. Ижевск",
            },
        ],
    }),
    (SectionType.FAQ, {
        "headline": "Частые вопросы",
        "items": [
            {
                "question": "Как долго хранится ваш хлеб?",
                "answer": "Хлеб без консервантов — 48 часов при комнатной температуре. Кондитерские изделия — от 5 до 30 дней в зависимости от вида (см. упаковку).",
            },
            {
                "question": "Делаете ли вы доставку?",
                "answer": "Да, по Увинскому району — бесплатно от 500 ₽. По Удмуртии — расчёт по тарифу. Юрлицам — отдельные условия, оставьте заявку через форму на странице «Оптовикам».",
            },
            {
                "question": "Можно ли заказать выпечку на праздник?",
                "answer": "Конечно. Куличи, пряничные домики, фигурное печенье — оформляются за 3 дня до даты. Свяжитесь с нами по телефону или через форму.",
            },
            {
                "question": "Где можно купить вашу продукцию?",
                "answer": "В фирменных магазинах в п. Ува (ул. Заводская, 5 и ул. Советская, 12), а также в крупных сетях Удмуртии. Полный список — на странице «Магазины».",
            },
        ],
    }),
    (SectionType.CTA, {
        "headline": "Поставки для бизнеса",
        "description": "Хлебобулочные изделия для магазинов, кафе и столовых",
        "button_text": "Связаться",
        "button_url": "/contacts",
    }),
    (SectionType.FORM, {
        "headline": "Связаться с нами",
        "description": "Оставьте контакты — менеджер перезвонит в течение рабочего дня",
        "fields": [
            {"name": "name", "type": "text", "label": "Имя", "required": True},
            {"name": "phone", "type": "tel", "label": "Телефон", "required": True},
            {"name": "message", "type": "textarea", "label": "Сообщение"},
        ],
        "button_text": "Отправить заявку",
        "form_slug": "contact",
        "source": "homepage",
    }),
    (SectionType.FOOTER, {
        "company_name": "ООО «Увинский хлебозавод»",
        "phone": "+7 (34130) 5-12-34",
        "email": "info@uva-hleb.ru",
        "address": "п. Ува, ул. Заводская, 5",
    }),
]


async def reseed_homepage() -> None:
    async with async_session_factory() as db:
        home = (
            await db.execute(select(Page).where(Page.slug == "/"))
        ).scalar_one_or_none()
        if home is None:
            home = Page(
                slug="/",
                title="Главная",
                status=PageStatus.PUBLISHED,
                seo_meta={
                    "title": "Увинские кренделя — Хлебобулочные изделия с 1964 года",
                    "description": "Свежая выпечка каждый день. Более 80 видов изделий. Натуральные ингредиенты.",
                },
            )
            db.add(home)
            await db.flush()
        else:
            await db.execute(delete(Section).where(Section.page_id == home.id))

        for i, (stype, props) in enumerate(HOME_SECTIONS):
            db.add(Section(page_id=home.id, type=stype, sort_order=i, props=props))

        await db.commit()
        print(f"Reseeded homepage with {len(HOME_SECTIONS)} sections.")


if __name__ == "__main__":
    asyncio.run(reseed_homepage())
