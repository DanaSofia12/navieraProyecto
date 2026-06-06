# Naviera Docs — comandos de despliegue local (Docker)
# Windows sin GNU Make: usa  make.bat up   o   .\make.bat sync

.PHONY: help start up up-fg up-prod down down-v down-prod restart rebuild build logs logs-prod ps status sync sync-inbox check install test migrate clean shell-backend shell-frontend

COMPOSE := docker compose
COMPOSE_PROD := $(COMPOSE) -f docker-compose.yml -f docker-compose.prod.yml
BACKEND := $(COMPOSE) exec backend

# Windows: sync vía .bat (pushd para rutas UNC del NAS)
# Linux/macOS: scripts/sync-inbox.sh
ifeq ($(OS),Windows_NT)
  SYNC_INBOX := cmd /c scripts\sync-inbox.bat
  CHECK_API := cmd /c scripts\check-api.bat
else
  SYNC_INBOX := bash scripts/sync-inbox.sh
  CHECK_API := curl -sf http://localhost:8000/health && curl -sf http://localhost:8000/inbox/pdfs | head -c 200
endif

.DEFAULT_GOAL := help

help: ## Lista de comandos
	@echo.
	@echo   Naviera Docs — despliegue con Docker
	@echo   =====================================
	@echo.
	@echo   make start       up + sync (levantar y copiar PDFs)
	@echo   make up          Dev: levanta todo (build + segundo plano)
	@echo   make up-prod     Prod: levanta con nginx + uvicorn workers
	@echo   make down        Dev: para y quita contenedores
	@echo   make down-prod   Prod: para y quita contenedores
	@echo   make restart     down + up
	@echo   make rebuild     Reconstruye imagenes y recrea contenedores
	@echo   make sync        Copia PDFs de backend/data/inbox al contenedor
	@echo   make status      Estado de los contenedores
	@echo   make check       Prueba health + inbox + crear envio
	@echo   make logs        Logs de servicios (anyade -prod para produccion)
	@echo   make build       Solo construye imagenes
	@echo   make install     Dependencias locales (venv + npm, opcional)
	@echo   make test        pytest en el contenedor backend
	@echo   make migrate     Alembic upgrade head
	@echo   make clean       Limpia caches Python
	@echo   make down-v      down + borra volumenes (reset BD/inbox)
	@echo.
	@echo   Dev URLs:  http://localhost:3211  (frontend)  http://localhost:9000/docs (API)
	@echo   Prod URLs: http://localhost:80    (frontend)  http://localhost:8000/docs (API)
	@echo.

start: up sync ## Levanta servicios y sincroniza inbox

up: ## Levanta todos los servicios
	$(COMPOSE) up -d --build

up-fg: ## Levanta en primer plano (ver logs en la misma ventana)
	$(COMPOSE) up --build

up-prod: ## Levanta en modo producción
	$(COMPOSE_PROD) up -d --build

down: ## Baja todos los servicios
	$(COMPOSE) down

down-v: ## Baja servicios y elimina volumenes (reset completo)
	$(COMPOSE) down -v

down-prod: ## Baja servicios de producción
	$(COMPOSE_PROD) down

restart: down up ## Reinicia todo

rebuild: ## Reconstruye imagenes y recrea contenedores
	$(COMPOSE) build
	$(COMPOSE) up -d --force-recreate

build: ## Construye imagenes sin arrancar
	$(COMPOSE) build

logs: ## Sigue logs de backend y frontend
	$(COMPOSE) logs -f
logs-prod: ## Sigue logs en producción
	$(COMPOSE_PROD) logs -f
logs-db:
	$(COMPOSE) logs -f postgres
logs-frontend:
	$(COMPOSE) logs -f frontend
logs-backend:
	$(COMPOSE) logs -f backend
logs-mailhog:
	$(COMPOSE) logs -f mailhog

ps status: ## Estado de contenedores
	$(COMPOSE) ps

sync: sync-inbox ## Sincroniza PDFs del host al volumen Docker

sync-inbox: ## Copia backend/data/inbox -> naviera-backend:/app/data/inbox
	$(SYNC_INBOX)

check: ## Comprueba que el API responde
	$(CHECK_API)

install: ## Instala deps locales (IDE); el dia a dia es solo Docker
	powershell -ExecutionPolicy Bypass -File scripts/install-deps.ps1

test: ## Tests backend en contenedor
	$(BACKEND) pytest tests -v

migrate: ## Migraciones Alembic
	$(BACKEND) alembic upgrade head

clean: ## Limpia caches pytest/mypy
	powershell -ExecutionPolicy Bypass -File scripts/clean.ps1

shell-backend: ## Shell en contenedor backend
	$(COMPOSE) exec backend bash

shell-frontend: ## Shell en contenedor frontend
	$(COMPOSE) exec frontend sh
