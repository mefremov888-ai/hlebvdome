# Bootstrap Guide — Run These Commands in Claude Code

After opening this project in VS Code with Claude Code, run these prompts IN ORDER:

## Step 1: Implement Backend Services
```
Read CLAUDE.md and implement all 17 services in backend/app/services/. 
Start with audit_service.py, then page_service.py, section_service.py, 
product_service.py, order_service.py, lead_service.py, validation_service.py, 
backup_service.py, notification_service.py, payment_service.py, 
keyword_service.py, wordstat_service.py, seo_service.py, campaign_service.py, 
tracking_service.py, schema_engine_service.py. auth_service.py already exists.
Follow the architecture spec in CLAUDE.md exactly.
```

## Step 2: Implement All API Endpoints  
```
Read CLAUDE.md and implement all 19 API endpoint modules in 
backend/app/api/v1/endpoints/. Each currently has a stub. 
Replace with full CRUD implementations following the spec. 
Total: 99 routes across auth, pages, sections, products, orders, 
leads, campaigns, agents, tracking, seo, keywords, schemas, settings, 
uploads, export, audit, integrations, components, public.
```

## Step 3: Implement AI Agents
```
Read CLAUDE.md and implement the 4 AI agents in backend/app/agents/:
base_executor.py (safety pipeline), llm_client.py (Claude API), 
content_agent.py, seo_agent.py (keyword-aware), cro_agent.py, design_agent.py.
```

## Step 4: Build Frontend
```
Read CLAUDE.md. Build the complete Next.js frontend with brand colors 
from tailwind.config.ts. Brand: Увинские кренделя (Uvinskie Krendelya).
Colors: orange #F39517, green #517F00. Premium editorial design. 
NO emojis. Serif headings (Playfair Display) + clean sans body (Raleway).
Build: root layout, site pages (catalog, product detail, checkout, tracking), 
admin panel (15 pages with JWT auth guard), all section components.
Logo is at /public/logo.png — use it with transparent background.
```

## Step 5: Test
```
Run docker-compose up -d, then docker-compose exec backend python -m app.seed,
then open localhost:3000 and verify the site works. Fix any issues.
```
