# Variables configurables
VENV = .venv/bin

.PHONY: help build run test clean docker-run docker-build docker-clean docker-re-run

help: ## Affiche cette aide
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-10s\033[0m %s\n", $$1, $$2}'

build: ## Crée le venv, installe les dépendances et prépare le .env
	python3.12 -m venv .venv 
	$(VENV)/pip install --upgrade pip
	$(VENV)/pip install -r app/requirements.txt
	@if [ ! -f app/.env ] && [ -f app/.env.example ]; then \
		cp app/.env.example app/.env; \
		echo "Fichier .env créé à partir de .env.example dans le dossier /app (pensez à le remplir)."; \
	fi

run: ## Lance l'application (python-dotenv chargera le .env)
	$(VENV)/python -m uvicorn app.main:app --reload

# ======== Tests

test: ## Exécute les tests avec pytest
	@$(VENV)/pip install -r tests/tests_requirements.txt > /dev/null
	$(VENV)/python -m pytest
	$(VENV)/ruff check

fix-ruff: ## Exécute ruff check --fix
	$(VENV)/ruff check --fix

# ======== Docker
docker-run:
	docker run --rm --env-file app/.env -p 8000:8000 --name velopulse velopulse

docker-build:
	docker build . -t velopulse

docker-clean:
	docker rmi -f velopulse

docker-stop:
	-docker stop velopulse

docker-re-run: docker-stop docker-build docker-run

clean: ## Supprime l'environnement virtuel et les caches
	rm -rf .venv __pycache__ .pytest_cache
