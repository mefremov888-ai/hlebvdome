"""Seed — creates initial data for Увинские кренделя."""
import asyncio
from app.core.database import async_session_factory, init_db
from app.models.models import *
from app.models.order_models import PickupLocation
from app.models.auth_models import AdminUser
from app.services.auth_service import AuthService
from app.seed_content import seed_content

async def seed():
    await init_db()
    async with async_session_factory() as db:
        # Admin user
        admin = AdminUser(email="admin@uva-hleb.ru", password_hash=AuthService.hash_password("admin123"),
            name="Администратор", role="admin")
        db.add(admin)

        # Pickup locations
        for loc_data in [
            {"name": "Магазин на Заводской", "address": "п. Ува, ул. Заводская, д. 5", "short_address": "ул. Заводская, 5",
             "phone": "+7 (34130) 5-12-34", "working_hours": {"mon-fri": "07:00-20:00", "sat-sun": "08:00-18:00"},
             "latitude": 56.9889, "longitude": 52.2047, "sort_order": 0},
            {"name": "Магазин на Советской", "address": "п. Ува, ул. Советская, д. 12", "short_address": "ул. Советская, 12",
             "phone": "+7 (34130) 5-43-21", "working_hours": {"mon-fri": "07:00-20:00", "sat-sun": "08:00-18:00"},
             "latitude": 56.9912, "longitude": 52.2089, "sort_order": 1},
        ]:
            db.add(PickupLocation(**loc_data))

        # Product categories
        cats = {}
        for name, slug in [("Хлеб","bread"),("Выпечка","pastry"),("Печенье","cookies"),("Кексы","cakes"),("Пряники","pretzels")]:
            c = ProductCategory(name=name, slug=slug)
            db.add(c); cats[slug] = c
        await db.flush()

        # Products
        products = [
            {"name":"Батон «Нарезной»","slug":"baton-nareznoj","price":42,"category":cats["bread"],"short_description":"в/с · 0,4 кг","is_featured":True},
            {"name":"Хлеб «Пшеничный»","slug":"hleb-pshenichnyj","price":38,"category":cats["bread"],"short_description":"формовой · 0,55 кг"},
            {"name":"Круассан со сгущёнкой","slug":"kruassan-sgushchenka","price":89,"category":cats["pastry"],"short_description":"слоёное тесто · 85 г","is_new":True},
            {"name":"Печенье «Увинское»","slug":"pechenye-uvinskoe","price":55,"category":cats["cookies"],"short_description":"сахарное · уп. 350 г","is_featured":True},
            {"name":"Пряники «Медовые»","slug":"pryaniki-medovye","price":65,"category":cats["pretzels"],"short_description":"заварные, глазированные · 400 г","is_featured":True},
            {"name":"Кекс «Увинский»","slug":"keks-uvinskij","price":95,"category":cats["cakes"],"short_description":"фирменный · 300 г","is_new":True},
            {"name":"Рулет «Шоколадный»","slug":"rulet-shokoladnyj","price":120,"category":cats["cakes"],"short_description":"бисквитный · 300 г"},
            {"name":"Корзиночка с кремом","slug":"korzinochka","price":45,"category":cats["pastry"],"short_description":"песочная · 90 г"},
        ]
        for p in products:
            cat = p.pop("category")
            db.add(Product(category_id=cat.id, in_stock=True, **p))

        # Design tokens (brand colors)
        for name, cat, val in [
            ("brand-orange","color",{"hex":"#F39517","rgb":"243,149,23"}),
            ("brand-orange-light","color",{"hex":"#FBAA3D","rgb":"251,170,61"}),
            ("brand-green","color",{"hex":"#517F00","rgb":"81,127,0"}),
            ("brand-green-light","color",{"hex":"#6DAC00","rgb":"109,172,0"}),
        ]:
            db.add(DesignToken(name=name, category=cat, value=val))

        # Site settings
        for key, val, cat in [
            ("site_name", {"ru": "Увинские кренделя", "en": "Uvinskie Krendelya"}, "general"),
            ("site_description", {"ru": "Завод хлебобулочных изделий с 1964 года"}, "general"),
            ("contact_phone", "+7 (34130) 5-12-34", "contacts"),
            ("contact_email", "info@uva-hleb.ru", "contacts"),
        ]:
            db.add(SiteSetting(key=key, value=val if isinstance(val,dict) else {"value":val}, category=cat))

        # Contact form
        db.add(FormDefinition(name="Обратная связь", slug="contact",
            fields=[{"name":"name","type":"text","label":"Имя","required":True},
                    {"name":"phone","type":"tel","label":"Телефон","required":True},
                    {"name":"message","type":"textarea","label":"Сообщение"}],
            success_message="Спасибо! Мы свяжемся с вами в ближайшее время."))

        # Pages (home, about, contacts)
        home = Page(slug="/", title="Главная", status=PageStatus.PUBLISHED,
            seo_meta={"title":"Увинские кренделя — Хлебобулочные изделия с 1964 года",
                      "description":"Свежая выпечка каждый день. Более 80 видов изделий. Натуральные ингредиенты."})
        db.add(home); await db.flush()
        for i, (stype, props) in enumerate([
            (SectionType.HEADER, {"logo_url":"/logo.png","nav_items":[{"label":"Каталог","url":"/catalog"},{"label":"О заводе","url":"/about"},{"label":"Магазины","url":"/contacts"},{"label":"Оптовикам","url":"/wholesale"}]}),
            (SectionType.HERO, {"headline":"Хлеб, который помнит вкус настоящего","subheadline":"Более 80 видов хлебобулочных и кондитерских изделий","button_text":"Каталог продукции","button_url":"/catalog"}),
            (SectionType.PRODUCT_GRID, {"headline":"Наша продукция","source":"featured","max_items":8,"columns":4}),
            (SectionType.IMAGE_BLOCK, {"headline":"Наше производство","images":[
                {"url":"/photos/production-1.jpg","alt":"Цех выпечки"},
                {"url":"/photos/production-2.jpg","alt":"Замес теста"},
                {"url":"/photos/production-3.jpg","alt":"Печи"},
                {"url":"/photos/production-4.jpg","alt":"Готовая продукция"},
            ],"caption":"Современное оборудование, традиционные рецепты"}),
            (SectionType.TESTIMONIALS, {"headline":"Что говорят покупатели","items":[
                {"quote":"Хлеб как в детстве — настоящий, без ничего лишнего. Беру каждую неделю.","author":"Ирина М.","role":"п. Ува"},
                {"quote":"Заказывали для кафе — поставки точно в срок, качество стабильное от партии к партии.","author":"Алексей П.","role":"кафе «Уют», г. Можга"},
                {"quote":"Пряники медовые — лучшие в Удмуртии, проверено лично. Подарочные коробки разлетаются.","author":"Светлана К.","role":"г. Ижевск"},
            ]}),
            (SectionType.FAQ, {"headline":"Частые вопросы","items":[
                {"question":"Как долго хранится ваш хлеб?","answer":"Хлеб без консервантов — 48 часов при комнатной температуре. Кондитерские изделия — от 5 до 30 дней в зависимости от вида (см. упаковку)."},
                {"question":"Делаете ли вы доставку?","answer":"Да, по Увинскому району — бесплатно от 500 ₽. По Удмуртии — расчёт по тарифу. Юрлицам — отдельные условия, оставьте заявку через форму на странице «Оптовикам»."},
                {"question":"Можно ли заказать выпечку на праздник?","answer":"Конечно. Куличи, пряничные домики, фигурное печенье — оформляются за 3 дня до даты. Свяжитесь с нами по телефону или через форму."},
                {"question":"Где можно купить вашу продукцию?","answer":"В фирменных магазинах в п. Ува (ул. Заводская, 5 и ул. Советская, 12), а также в крупных сетях Удмуртии. Полный список — на странице «Магазины»."},
            ]}),
            (SectionType.CTA, {"headline":"Поставки для бизнеса","description":"Хлебобулочные изделия для магазинов, кафе и столовых","button_text":"Связаться","button_url":"/contacts"}),
            (SectionType.FORM, {"headline":"Связаться с нами","description":"Оставьте контакты — менеджер перезвонит в течение рабочего дня","fields":[
                {"name":"name","type":"text","label":"Имя","required":True},
                {"name":"phone","type":"tel","label":"Телефон","required":True},
                {"name":"message","type":"textarea","label":"Сообщение"},
            ],"button_text":"Отправить заявку"}),
            (SectionType.FOOTER, {"company_name":"ООО «Увинский хлебозавод»","phone":"+7 (34130) 5-12-34","email":"info@uva-hleb.ru","address":"п. Ува, ул. Заводская, 5"}),
        ]):
            db.add(Section(page_id=home.id, type=stype, sort_order=i, props=props))

        about = Page(slug="about", title="О заводе", status=PageStatus.PUBLISHED)
        db.add(about); await db.flush()
        db.add(Section(page_id=about.id, type=SectionType.TEXT_BLOCK, sort_order=0,
            props={"headline":"Шестьдесят лет настоящего хлеба",
                   "content":"Увинский хлебозавод работает с 1964 года. За это время мы освоили более 80 рецептов."}))

        contacts = Page(slug="contacts", title="Контакты", status=PageStatus.PUBLISHED)
        db.add(contacts)

        # Demo content (Recipes, Blog, Seasonal, FAQ) — idempotent by slug.
        added = await seed_content(db)

        await db.commit()
        print("✅ Seed complete!")
        print("   Admin: admin@uva-hleb.ru / admin123")
        print("   Products: 8, Categories: 5, Locations: 2")
        print(
            f"   Content seeded: recipes +{added['recipes']}, articles +{added['articles']}, "
            f"seasonal +{added['seasonal']}, faq +{added['faq']}"
        )

if __name__ == "__main__":
    asyncio.run(seed())
