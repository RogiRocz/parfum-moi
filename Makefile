COMPOSE = docker compose

.PHONY: up down restart logs ps uv uv-add uv-rm uv-sync manage migrate makemigrations bun bun-add sh-back sh-front sh-db

# Captura argumentos extras passados após o comando (ex: make uv-add fastapi)
ARGS = $(filter-out $@,$(MAKECMDGOALS))

# --- Orquestração Docker Compose ---
up:
	$(COMPOSE) up -d
	@echo "API: http://localhost:8000  |  Frontend: http://localhost:8080"

down:
	$(COMPOSE) down

restart:
	$(COMPOSE) restart

logs:
	$(COMPOSE) logs -f

ps:
	$(COMPOSE) ps

# --- Atalhos do UV (Backend) ---
# Ex: make uv-add django-ninja httpx
uv-add:
	$(COMPOSE) exec backend uv add $(ARGS)

# Ex: make uv-rm httpx
uv-rm:
	$(COMPOSE) exec backend uv remove $(ARGS)

uv-sync:
	$(COMPOSE) exec backend uv sync

# Passa qualquer subcomando direto para o uv (Ex: make uv run pytest)
uv:
	$(COMPOSE) exec backend uv $(ARGS)

# --- Atalhos do Django (Backend) ---
# Ex: make manage createsuperuser  ou  make manage startapp users
manage:
	$(COMPOSE) exec backend uv run python manage.py $(ARGS)

migrate:
	$(COMPOSE) exec backend uv run python manage.py migrate

makemigrations:
	$(COMPOSE) exec backend uv run python manage.py makemigrations $(ARGS)

seed:
	$(COMPOSE) exec api python manage.py seed

seed-local:
	cd apps/api && uv run python manage.py migrate && uv run python manage.py seed

test: # Preciso criar os arquivos de testes

# --- Atalhos do Bun (Frontend) ---
# Ex: make bun-add lucide-react
bun-add:
	$(COMPOSE) exec frontend bun add $(ARGS)

# Passa qualquer subcomando direto para o bun (Ex: make bun test)
bun:
	$(COMPOSE) exec frontend bun $(ARGS)

# --- Acesso rápido aos terminais ---
sh-back:
	$(COMPOSE) exec backend bash

sh-front:
	$(COMPOSE) exec frontend sh

sh-db:
	$(COMPOSE) exec postgres psql -U $${POSTGRES_USER} -d $${POSTGRES_DB}

# Evita que o Make reclame dos argumentos extras como alvos inexistentes
%:
	@:
