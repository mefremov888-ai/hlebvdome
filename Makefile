up:
	docker-compose up -d
down:
	docker-compose down
build:
	docker-compose up -d --build
seed:
	docker-compose exec backend python -m app.seed
logs:
	docker-compose logs -f
shell-backend:
	docker-compose exec backend bash
shell-frontend:
	docker-compose exec frontend sh
test:
	docker-compose exec backend pytest -v
