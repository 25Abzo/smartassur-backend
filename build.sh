#!/usr/bin/env bash
# Script de build pour Render
set -o errexit

echo "→ Installation libmagic (Linux)..."
apt-get install -y libmagic1 2>/dev/null || true

echo "→ Installation des dépendances..."
pip install uv
uv sync --frozen

echo "→ Collecte des fichiers statiques..."
uv run python manage.py collectstatic --no-input

echo "→ Application des migrations..."
uv run python manage.py migrate

echo "→ Création admin par défaut..."
uv run python manage.py create_admin

echo "✅ Build terminé"
