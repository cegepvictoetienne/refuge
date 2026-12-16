# Variables
# projet Python >= 3.14 (uuid.uuid7 dans prepare_db.py) ;
# le python3 système (Xcode CLT) est souvent en 3.9, d'où cette recherche explicite.
PYTHON      := $(shell command -v python3.14 || command -v python3.15 || command -v python3)
VENV        := venv
VENV_BIN    := $(VENV)/bin
SITE_DIR    := site
SRC         := src
BRUNO_DIR   := tests

.PHONY: help install build serve clean pre-build rebuild deploy bruno


help:
	@echo "Cibles disponibles :"
	@echo "  make install     - Crée le venv et installe les dépendances"
	@echo "  make build       - Pipeline complet : pre-build -> docker compose"
	@echo "  make clean       - Supprime le dossier site/ et les caches"
	@echo "  make run         - Démarre le site"
	@echo "  make stop        - Arrête le site"
	@echo "  make rebuild     - clean + build"
	@echo "  make bruno       - Ouvre Bruno avec la collection $(BRUNO_DIR)/"

# --- Installation ---
$(VENV)/bin/activate:
	@$(PYTHON) -c 'import sys; sys.exit(0 if sys.version_info >= (3, 14) else 1)' || \
		(echo "Erreur : le projet exige Python >= 3.14, mais $(PYTHON) est en $$($(PYTHON) --version 2>&1)."; \
		 echo "Installez une version récente (ex. brew install python@3.14) et relancez make."; exit 1)
	$(PYTHON) -m venv $(VENV)
	$(VENV_BIN)/pip install --upgrade pip
	$(VENV_BIN)/pip install -r requirements.txt

install: $(VENV)/bin/activate

# --- Étapes pre-build (avant docker compose) ---
pre-build: install
	@echo "==> Pre-build : génération de la base de données"
	mkdir -p $(SITE_DIR)
	cd $(SRC) && ../$(VENV_BIN)/python prepare_db.py
	@echo "==> Pre-build terminé"

# --- Build Docker Compose ---
build: pre-build
	@echo "==> Docker Compose"
	docker compose up -d --build

run: 
	@echo "==> Docker Compose"
	docker compose up -d --build

stop: 
	@echo "==> Stop Docker Compose"
	docker compose down

# --- Bruno (tests d'API) ---
bruno:
ifeq ($(OS),Windows_NT)
# Bruno ignore les dossiers passés en argument sous Windows : on le lance via son
# protocole bruno://, et il rouvre les collections déjà ouvertes auparavant.
	@echo "Premiere utilisation : dans Bruno, Open Collection puis $(CURDIR)/$(BRUNO_DIR)"
	@powershell -NoProfile -Command "Start-Process 'bruno://app'"
else
# Bruno n'accepte un dossier qu'une fois sa fenêtre prête, d'où l'attente au démarrage.
	@pgrep -x Bruno >/dev/null || { open -a Bruno && sleep 5; }
	@open -a Bruno "$(CURDIR)/$(BRUNO_DIR)"
endif

# --- Nettoyage ---
clean:
	rm -rf $(SITE_DIR)
	rm -rf .cache
	find . -type d -name __pycache__ -exec rm -rf {} +

rebuild: clean build