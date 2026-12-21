# Atalhos OPCIONAIS: a fonte da verdade é o mise.toml. Tudo aqui só delega ao mise
# (`mise tasks` lista as tarefas). Sem `make` instalado, use `mise run <tarefa>`.
#
# Argumentos extras viram argumentos do comando: make manage createsuperuser

MISE ?= $(if $(wildcard bin/mise),./bin/mise,mise)
ARGS  = $(filter-out $@,$(MAKECMDGOALS))

.DEFAULT_GOAL := help
.PHONY: help setup dev test lint build migrate makemigrations roles bootstrap manage uv bun \
        up watch down restart logs ps sh-back sh-front sh-db

help:
	@$(MISE) tasks

# --- Sem Docker (SQLite) ---
setup dev test lint:
	@$(MISE) run $@

build:
	@$(MISE) run web:build

migrate:
	@$(MISE) run db:migrate

makemigrations:
	@$(MISE) run db:makemigrations -- $(ARGS)

roles:
	@$(MISE) run db:roles

bootstrap:
	@$(MISE) run db:bootstrap

# Ex: make manage createsuperuser
manage:
	@$(MISE) run api:manage -- $(ARGS)

# Ex: make uv add requests   |   make bun add pinia
uv:
	@$(MISE) run api:uv -- $(ARGS)

bun:
	@$(MISE) run web:bun -- $(ARGS)

# --- Docker (opcional: Postgres + API + Web em containers) ---
up:
	@$(MISE) run docker:up

watch:
	@$(MISE) run docker:watch

down:
	@$(MISE) run docker:down

restart:
	@$(MISE) run docker:compose -- restart

logs:
	@$(MISE) run docker:logs

ps:
	@$(MISE) run docker:ps

sh-back:
	@$(MISE) run docker:compose -- exec backend bash

sh-front:
	@$(MISE) run docker:compose -- exec frontend sh

sh-db:
	@$(MISE) run docker:compose -- exec postgres sh -c 'psql -U "$$POSTGRES_USER" -d "$$POSTGRES_DB"'

# Evita que o Make reclame dos argumentos extras como alvos inexistentes
%:
	@:
