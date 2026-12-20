SHELL := /bin/sh
COMPOSE ?= docker compose
LAN_COMPOSE := $(COMPOSE) -f compose.yaml -f compose.lan.yaml
ENV_FILE ?= .env
BACKEND_PYTHON ?= python3.12
BACKEND_VENV ?= backend/.venv
BACKEND_BIN := $(BACKEND_VENV)/bin

.DEFAULT_GOAL := help

.PHONY: lan-smoke local-smoke help prerequisites setup config up up-voice up-lan lan-ca up-redis wait ps logs down down-lan reset database-shell redis-cli verify-database local-url backend-install backend-run backend-migrate backend-migration-check backend-migration-downgrade backend-compile-check backend-format-check backend-lint backend-typecheck backend-test pre-pr-check mobile-install mobile-start mobile-ios mobile-android mobile-doctor mobile-typecheck mobile-test terraform-validate container-build

help: ## Show local development commands.
	@awk 'BEGIN {FS = ":.*## "}; /^[a-zA-Z0-9_-]+:.*## / {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

prerequisites: ## Verify required local tools.
	@sh scripts/check-prerequisites.sh

setup: prerequisites ## Create .env from the safe local example when absent and validate Compose.
	@if [ ! -f "$(ENV_FILE)" ]; then cp .env.example "$(ENV_FILE)"; echo "Created $(ENV_FILE) from .env.example"; fi
	@$(MAKE) config

config: ## Validate the resolved Docker Compose configuration.
	@test -f "$(ENV_FILE)" || { echo "Missing $(ENV_FILE). Run 'make setup'."; exit 1; }
	@$(COMPOSE) --env-file "$(ENV_FILE)" config --quiet

up: setup ## Build and start the complete local RoadTalk voice stack.
	@$(COMPOSE) --env-file "$(ENV_FILE)" up -d --build --wait database livekit backend
	@$(MAKE) local-url

up-voice: up ## Compatibility alias for the default voice-ready stack.

up-lan: setup ## Start the voice-ready stack behind opt-in LAN HTTPS.
	@test -n "$(ROADTALK_LAN_HOST)" || { echo "Set ROADTALK_LAN_HOST to this computer's private IP address."; exit 1; }
	@ROADTALK_LAN_HOST="$(ROADTALK_LAN_HOST)" $(LAN_COMPOSE) --env-file "$(ENV_FILE)" up -d --build --wait
	@port="${ROADTALK_LAN_HTTPS_PORT:-8443}"; echo "RoadTalk LAN: https://$(ROADTALK_LAN_HOST):$port/"
	@echo "Run 'make lan-ca ROADTALK_LAN_HOST=$(ROADTALK_LAN_HOST)' and trust the certificate on each test device."

lan-ca: ## Export the local HTTPS certificate authority for trusted test devices.
	@test -n "$(ROADTALK_LAN_HOST)" || { echo "Set ROADTALK_LAN_HOST to this computer's private IP address."; exit 1; }
	@mkdir -p .local
	@ROADTALK_LAN_HOST="$(ROADTALK_LAN_HOST)" $(LAN_COMPOSE) --env-file "$(ENV_FILE)" cp gateway:/data/caddy/pki/authorities/local/root.crt .local/roadtalk-local-ca.crt
	@echo "Certificate authority: .local/roadtalk-local-ca.crt"

up-redis: setup ## Start API, PostgreSQL/PostGIS, and optional Redis; wait until healthy.
	@$(COMPOSE) --env-file "$(ENV_FILE)" --profile redis up -d --build --wait
	@$(MAKE) local-url

local-smoke: ## Verify running local database, migration heads and API health without modifying data.
	@ENV_FILE="$(ENV_FILE)" sh scripts/local-runtime-smoke.sh

lan-smoke: ## Verify LAN gateway HTTPS with the exported local CA (read-only).
	@ROADTALK_LAN_HOST="$(ROADTALK_LAN_HOST)" ENV_FILE="$(ENV_FILE)" python3 scripts/lan-smoke.py

wait: ## Wait for the local database to become healthy.
	@sh scripts/wait-for-local-services.sh

ps: ## Show local service status.
	@$(COMPOSE) --env-file "$(ENV_FILE)" ps

logs: ## Follow local service logs.
	@$(COMPOSE) --env-file "$(ENV_FILE)" logs --follow --tail=200

down: ## Stop loopback-only local services without deleting data.
	@$(COMPOSE) --env-file "$(ENV_FILE)" --profile redis --profile voice down

down-lan: ## Stop the LAN HTTPS stack without deleting data.
	@test -n "$(ROADTALK_LAN_HOST)" || { echo "Set ROADTALK_LAN_HOST to this computer's private IP address."; exit 1; }
	@ROADTALK_LAN_HOST="$(ROADTALK_LAN_HOST)" $(LAN_COMPOSE) --env-file "$(ENV_FILE)" --profile redis down

reset: ## Delete local containers and data; requires CONFIRM_RESET=yes.
	@test "$(CONFIRM_RESET)" = "yes" || { echo "Refusing destructive reset. Re-run with CONFIRM_RESET=yes."; exit 1; }
	@$(COMPOSE) --env-file "$(ENV_FILE)" --profile redis --profile voice down --volumes --remove-orphans

database-shell: ## Open psql inside the local database container.
	@$(COMPOSE) --env-file "$(ENV_FILE)" exec database psql -U "$${POSTGRES_USER:-roadtalk}" -d "$${POSTGRES_DB:-roadtalk}"

redis-cli: ## Open redis-cli when the optional Redis profile is running.
	@$(COMPOSE) --env-file "$(ENV_FILE)" --profile redis exec redis redis-cli

verify-database: ## Verify PostgreSQL and PostGIS are available.
	@$(COMPOSE) --env-file "$(ENV_FILE)" exec -T database psql -U "$${POSTGRES_USER:-roadtalk}" -d "$${POSTGRES_DB:-roadtalk}" -v ON_ERROR_STOP=1 -c "SELECT current_database(), PostGIS_Full_Version();"

local-url: ## Print the configured local web, API, operations, and docs URLs.
	@test -f "$(ENV_FILE)" || { echo "Missing $(ENV_FILE). Run 'make setup'."; exit 1; }
	@set -a; . ./$(ENV_FILE); set +a; \
		port="$${BACKEND_PORT:-8000}"; \
		echo "RoadTalk web:  http://127.0.0.1:$$port/"; \
		echo "RoadTalk ops:  http://127.0.0.1:$$port/ops"; \
		echo "RoadTalk API:  http://127.0.0.1:$$port/api/v1"; \
		echo "RoadTalk docs: http://127.0.0.1:$$port/docs"

backend-install: ## Create the backend virtual environment and install development dependencies.
	@$(BACKEND_PYTHON) -m venv "$(BACKEND_VENV)"
	@$(BACKEND_BIN)/pip install -e 'backend[dev]'

backend-run: ## Run the local FastAPI development server on BACKEND_PORT.
	@test -f "$(ENV_FILE)" || { echo "Missing $(ENV_FILE). Run 'make setup'."; exit 1; }
	@set -a; . ./$(ENV_FILE); set +a; cd backend && ../$(BACKEND_BIN)/uvicorn app.main:app --host 127.0.0.1 --port "$${BACKEND_PORT:-8000}" --reload

backend-migrate: ## Upgrade the configured database to the latest migration.
	@test -f "$(ENV_FILE)" || { echo "Missing $(ENV_FILE). Run 'make setup'."; exit 1; }
	@set -a; . ./$(ENV_FILE); set +a; cd backend && ../$(BACKEND_BIN)/alembic upgrade head

backend-migration-check: ## Fail when metadata differs from the migrated database.
	@test -f "$(ENV_FILE)" || { echo "Missing $(ENV_FILE). Run 'make setup'."; exit 1; }
	@set -a; . ./$(ENV_FILE); set +a; cd backend && ../$(BACKEND_BIN)/alembic check

backend-migration-downgrade: ## Downgrade one revision (local recovery/testing only).
	@test -f "$(ENV_FILE)" || { echo "Missing $(ENV_FILE). Run 'make setup'."; exit 1; }
	@set -a; . ./$(ENV_FILE); set +a; cd backend && ../$(BACKEND_BIN)/alembic downgrade -1

backend-compile-check: ## Compile backend Python to catch syntax/corrupt-edit failures.
	@$(BACKEND_BIN)/python -m compileall -q backend/app backend/tests backend/migrations

backend-format-check: ## Check backend formatting.
	@$(BACKEND_BIN)/ruff format --check backend

backend-lint: ## Lint the backend.
	@$(BACKEND_BIN)/ruff check backend

backend-typecheck: ## Type-check the backend.
	@cd backend && ../$(BACKEND_BIN)/mypy app tests

backend-test: ## Run backend tests with branch coverage.
	@cd backend && ../$(BACKEND_BIN)/pytest --cov=app --cov-branch --cov-report=term-missing

pre-pr-check: backend-compile-check backend-format-check backend-lint backend-typecheck backend-test ## Run fast backend PR gates before opening a PR.
	@echo "Backend pre-PR checks passed. For migration changes also run: make backend-migrate backend-migration-check"

mobile-install: ## Install the locked mobile dependencies.
	@cd mobile && npm ci

mobile-start: ## Start Metro and derive the API URL from BACKEND_PORT unless overridden.
	@test -f "$(ENV_FILE)" || { echo "Missing $(ENV_FILE). Run 'make setup'."; exit 1; }
	@set -a; . ./$(ENV_FILE); set +a; \
		export EXPO_PUBLIC_API_BASE_URL="$${EXPO_PUBLIC_API_BASE_URL:-http://localhost:$${BACKEND_PORT:-8000}/api/v1}"; \
		cd mobile && npm start

mobile-ios: ## Generate/run iOS with the configured local API endpoint.
	@test -f "$(ENV_FILE)" || { echo "Missing $(ENV_FILE). Run 'make setup'."; exit 1; }
	@set -a; . ./$(ENV_FILE); set +a; \
		export EXPO_PUBLIC_API_BASE_URL="$${EXPO_PUBLIC_API_BASE_URL:-http://localhost:$${BACKEND_PORT:-8000}/api/v1}"; \
		cd mobile && npm run ios

mobile-android: ## Generate/run Android with the configured local API endpoint.
	@test -f "$(ENV_FILE)" || { echo "Missing $(ENV_FILE). Run 'make setup'."; exit 1; }
	@set -a; . ./$(ENV_FILE); set +a; \
		export EXPO_PUBLIC_API_BASE_URL="$${EXPO_PUBLIC_API_BASE_URL:-http://localhost:$${BACKEND_PORT:-8000}/api/v1}"; \
		cd mobile && npm run android

mobile-doctor: ## Validate Expo dependency and project configuration.
	@cd mobile && npm run doctor

mobile-typecheck: ## Type-check the mobile application.
	@cd mobile && npm run typecheck

mobile-test: ## Run mobile foundation tests.
	@cd mobile && npm test

terraform-validate: ## Validate disabled Terraform plans and cost/security guardrails.
	@sh scripts/ci/validate-terraform.sh

container-build: ## Build the backend container locally for the current architecture.
	@docker build --file backend/Dockerfile --tag roadtalk-backend:local .
