"""FastAPI application — Увинские кренделя Platform."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from app.core.config import get_settings
from app.core.database import init_db, close_db

settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await close_db()

app = FastAPI(title=settings.APP_NAME, version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.ALLOWED_ORIGINS, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/api/health")
async def health():
    return {"status": "healthy", "app": settings.APP_NAME}

# Routers
from app.api.v1.endpoints import (auth, pages, sections, products, orders, leads, campaigns,
    agents, tracking, seo, keywords, schemas, settings as settings_ep, uploads, export, audit,
    integrations, components, public, content)

app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(pages.router, prefix="/api/v1/pages", tags=["Pages"])
app.include_router(sections.router, prefix="/api/v1/pages", tags=["Sections"])
app.include_router(components.router, prefix="/api/v1/components", tags=["Components"])
app.include_router(products.router, prefix="/api/v1/products", tags=["Products"])
app.include_router(orders.router, prefix="/api/v1/orders", tags=["Orders"])
app.include_router(leads.router, prefix="/api/v1/leads", tags=["Leads"])
app.include_router(campaigns.router, prefix="/api/v1/campaigns", tags=["Campaigns"])
app.include_router(agents.router, prefix="/api/v1/agents", tags=["AI Agents"])
app.include_router(tracking.router, prefix="/api/v1/tracking", tags=["Tracking"])
app.include_router(seo.router, prefix="/api/v1/seo", tags=["SEO"])
app.include_router(keywords.router, prefix="/api/v1/seo/keywords", tags=["SEO Keywords"])
app.include_router(schemas.router, prefix="/api/v1/schemas", tags=["Schemas"])
app.include_router(settings_ep.router, prefix="/api/v1/settings", tags=["Settings"])
app.include_router(uploads.router, prefix="/api/v1/uploads", tags=["Uploads"])
app.include_router(export.router, prefix="/api/v1/export", tags=["Export"])
app.include_router(audit.router, prefix="/api/v1/audit", tags=["Audit"])
app.include_router(integrations.router, prefix="/api/v1/integrations", tags=["Integrations"])
app.include_router(public.router, prefix="/api/v1/public", tags=["Public"])
app.include_router(content.router, prefix="/api/v1/content", tags=["Content"])
