# 🛡️ SmartAssur – Plateforme de Gestion d'Assurance

Système de gestion d'assurance développé par **Force N** — Sénégal.
Gestion des clients, contrats, paiements, demandes et authentification par rôles.

## 🧰 Stack technique

| Technologie | Version |
|---|---|
| Python | 3.11 |
| Django | 5.x |
| Django REST Framework | 3.x |
| JWT | djangorestframework-simplejwt |
| Base de données | PostgreSQL 18 |
| Driver PostgreSQL | psycopg v3 |
| Gestionnaire de paquets | uv |

---

## ✅ Prérequis

| Outil | Version | Lien |
|---|---|---|
| **uv** | Latest | [Installation](https://docs.astral.sh/uv/getting-started/installation/) |
| **PostgreSQL** | 16+ | [Windows/Mac/Linux](https://www.postgresql.org/download/) |
| **Git** | Latest | [git-scm.com](https://git-scm.com/downloads) |

> ⚠️ Pas besoin d'installer Python manuellement — **uv gère Python automatiquement**.

---

## 🚀 Installation (nouveaux membres)

### 1. Cloner le projet

```bash
git clone https://github.com/abdoulaye-dev/smartassur-backend.git
cd smartassur-backend
```

### 2. Installer les dépendances

```bash
uv sync
```

> Une seule commande — uv lit `uv.lock` et installe Python 3.11 + toutes les dépendances exactes.

### 3. Configurer les variables d'environnement

```bash
# Windows
copy .env.example .env

# Mac/Linux
cp .env.example .env
```

Ouvrez `.env` et remplissez les valeurs (voir section [Configuration .env](#-configuration-env)).

### 4. Créer la base de données PostgreSQL

Ouvrez **pgAdmin** ou **psql** et exécutez :

```sql
CREATE USER smartassur_user WITH PASSWORD 'votre_mot_de_passe';
CREATE DATABASE smartassur_db OWNER smartassur_user;
GRANT ALL PRIVILEGES ON DATABASE smartassur_db TO smartassur_user;
```

### 5. Appliquer les migrations

```bash
uv run python manage.py migrate
```

### 6. Créer le superutilisateur

```bash
uv run python manage.py createsuperuser
# Email    : admin@smartassur.sn
# Password : choisissez un mot de passe fort
```

### 7. Lancer le serveur

```bash
uv run python manage.py runserver
```

Accès :
- **API** → http://localhost:8000/api/v1/
- **Admin** → http://localhost:8000/admin/
- **Login JWT** → `POST http://localhost:8000/api/auth/login/`

---

## 🔐 Configuration .env

Copiez `.env.example` en `.env` et remplissez chaque variable :

```env
# ── Django ────────────────────────────────────────────────
# Clé secrète Django — générer avec : uv run python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
SECRET_KEY=your-secret-key-here

# Mode debug (True en dev, False en prod)
DEBUG=True

# Hôtes autorisés (séparés par des virgules)
ALLOWED_HOSTS=localhost,127.0.0.1

# ── PostgreSQL ────────────────────────────────────────────
# Nom de la base de données
DB_NAME=smartassur_db

# Utilisateur PostgreSQL
DB_USER=smartassur_user

# Mot de passe PostgreSQL
DB_PASSWORD=your_db_password

# Hôte PostgreSQL
DB_HOST=localhost

# ⚠️ Port 5433 si PostgreSQL 18 — 5432 si PostgreSQL 16/17
DB_PORT=5433

# ── JWT ───────────────────────────────────────────────────
# Durée de vie du token d'accès (en minutes)
JWT_ACCESS_TOKEN_LIFETIME=60

# Durée de vie du token de rafraîchissement (en jours)
JWT_REFRESH_TOKEN_LIFETIME=7

# ── CORS ─────────────────────────────────────────────────
# URL du frontend autorisé (Next.js en local)
CORS_ALLOWED_ORIGINS=http://localhost:3000
```

---

## 📁 Structure du projet

```
smartassur-backend/
│
├── smartassur/              ← Configuration Django (settings, urls, wsgi)
│   ├── __init__.py
│   ├── settings.py          ← Paramètres centraux (DB, DRF, JWT, CORS)
│   ├── urls.py              ← Routes principales
│   └── wsgi.py
│
├── apps/                    ← Applications métier
│   ├── users/               ← Auth, rôles (Admin / Agent / Client / Direction)
│   ├── clients/             ← Dossiers clients (KYC)
│   ├── contrats/            ← Contrats d'assurance
│   ├── paiements/           ← Paiements + score de risque
│   └── demandes/            ← Demandes de résiliation / modification
│
├── .env                     ← Variables d'environnement (⛔ ne jamais committer)
├── .env.example             ← Template .env (✅ committer)
├── .gitignore
├── .python-version          ← Version Python fixée par uv (3.11)
├── pyproject.toml           ← Dépendances du projet
├── uv.lock                  ← Lock file — garantit un env identique pour tous
└── manage.py
```

---

## ⚙️ Commandes utiles

```bash
# Créer des migrations après modification d'un modèle
uv run python manage.py makemigrations

# Appliquer les migrations
uv run python manage.py migrate

# Créer les migrations d'une app spécifique
uv run python manage.py makemigrations users

# Lancer le serveur de développement
uv run python manage.py runserver

# Lancer les tests
uv run pytest

# Lancer les tests avec détails
uv run pytest -v

# Ajouter une dépendance
uv add nom-du-paquet

# Ajouter une dépendance de développement
uv add --dev nom-du-paquet
```

---

## 🌿 Workflow Git de l'équipe

### Branches

| Branche | Rôle |
|---|---|
| `main` | Production — stable, protégée |
| `develop` | Intégration — base de travail commune |
| `feature/*` | Développement de fonctionnalités |

### Démarrer une fonctionnalité

```bash
# Toujours partir de develop à jour
git checkout develop
git pull origin develop

# Créer sa branche
git checkout -b feature/ma-fonctionnalite

# Travailler, committer, pousser
git add .
git commit -m "feat: description de la fonctionnalité"
git push origin feature/ma-fonctionnalite

# → Ouvrir une Pull Request vers develop sur GitHub
# → Un autre membre relit et approuve avant le merge
```

### Convention de commits

```bash
feat:     nouvelle fonctionnalité
fix:      correction de bug
docs:     documentation
refactor: refactoring sans changement de comportement
test:     ajout ou modification de tests
chore:    maintenance (dépendances, config...)
```

> ⚠️ **Règle absolue : aucun push direct sur `main`. Toujours passer par une PR.**

---

## 🗄️ Informations base de données

| Paramètre | Valeur |
|---|---|
| Nom | `smartassur_db` |
| Utilisateur | `smartassur_user` |
| Hôte | `localhost` |
| Port | **`5433`** ⚠️ (PostgreSQL 18 — pas le port par défaut 5432) |
| Driver Python | `psycopg` v3 (pas psycopg2) |

---

## 🧪 Tester l'API avec Postman

### Login

```
POST http://localhost:8000/api/auth/login/
Content-Type: application/json

{
    "email": "admin@smartassur.sn",
    "password": "votre_mot_de_passe"
}
```

Réponse :
```json
{
    "access": "eyJ...",
    "refresh": "eyJ..."
}
```

### Requête authentifiée

```
GET http://localhost:8000/api/v1/clients/
Authorization: Bearer eyJ...
```

---

*SmartAssur – Force N | Sénégal*
