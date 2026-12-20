.PHONY: up init watch down restart logs ps uv uv-init uv-add uv-add-dev uv-rm uv-sync manage migrate makemigrations seed seed-local test bun bun-init bun-add sh-back sh-front sh-db

USER_ID := $(shell id -u):$(shell id -g)

# Atalhos de configuração do usuário
EXEC_BACK = docker compose exec --user $(USER_ID) -e UV_CACHE_DIR=/tmp/uv-cache backend
RUN_BACK  = docker compose run --rm --no-deps --user $(USER_ID) -e UV_CACHE_DIR=/tmp/uv-cache backend
EXEC_FRONT = docker compose exec --user $(USER_ID) -e BUN_INSTALL_CACHE_DIR=/tmp/bun-cache frontend
RUN_FRONT  = docker compose run --rm --no-deps --user $(USER_ID) -e BUN_INSTALL_CACHE_DIR=/tmp/bun-cache frontend

# Captura argumentos extras passados após o comando (ex: make uv-add fastapi)
ARGS = $(filter-out $@,$(MAKECMDGOALS))

# --- Orquestração Docker Compose ---
init:
	docker compose run --rm --no-deps --user root backend mkdir -p /app/.venv /tmp/uv-cache && \
	docker compose run --rm --no-deps --user root backend chown -R $(USER_ID) /app/.venv /tmp/uv-cache
	docker compose run --rm --no-deps --user root frontend mkdir -p /app/node_modules && \
	docker compose run --rm --no-deps --user root frontend chown -R $(USER_ID) /app/node_modules

up:
	docker compose up -d
	@echo "API: http://localhost:8000  |  Frontend: http://localhost:8080"

down:
	docker compose down

restart:
	docker compose restart

logs:
	docker compose logs -f

ps:
	docker compose ps

watch:
	docker compose up -d
	@echo "API: http://localhost:8000  |  Frontend: http://localhost:8080"
	docker compose watch

# --- Atalhos do UV (Backend) ---
uv-init:
	$(RUN_BACK) uv init $(ARGS)

uv-add:
	$(RUN_BACK) uv add $(ARGS)

uv-add-dev:
	$(RUN_BACK) uv add --dev $(ARGS)

uv-rm:
	$(RUN_BACK) uv remove $(ARGS)

uv-sync:
	$(RUN_BACK) uv sync

# Passa qualquer subcomando direto para o uv (Ex: make uv run pytest)
uv:
	$(RUN_BACK) uv $(ARGS)

# --- Atalhos do Django (Backend) ---
# Ex: make manage createsuperuser  ou  make manage startapp users
manage:
	$(EXEC_BACK) uv run python src/manage.py $(ARGS)

migrate:
	$(EXEC_BACK) uv run python src/manage.py migrate

makemigrations:
	$(EXEC_BACK) uv run python src/manage.py makemigrations $(ARGS)

seed:
	$(EXEC_BACK) uv run python src/manage.py seed

seed-local:
	cd apps/api && uv run python src/manage.py migrate && uv run python src/manage.py seed

test:
	$(RUN_BACK) uv run pytest $(ARGS)

# --- Atalhos do Bun (Frontend) ---
bun-init:
	$(RUN_FRONT) bun init $(ARGS)

bun-add:
	$(RUN_FRONT) bun add $(ARGS)

bun:
	$(EXEC_FRONT) bun $(ARGS)

# --- Acesso rápido aos terminais (como root para inspeção/sistema) ---
sh-back:
	docker compose exec backend bash

sh-front:
	docker compose exec frontend sh

sh-db:
	docker compose exec postgres psql -U $${POSTGRES_USER} -d $${POSTGRES_DB}

# Evita que o Make reclame dos argumentos extras como alvos inexistentes
%:
	@:
