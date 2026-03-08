# 🚀 SmartAssur – Guide d'initialisation Backend
**Django + PostgreSQL + uv | Windows | Force N**

---

## 📋 Prérequis à installer

| Outil | Version | Lien |
|---|---|---|
| **uv** | Latest | https://docs.astral.sh/uv/getting-started/installation |
| **PostgreSQL** | 16 | https://www.postgresql.org/download/windows |
| **Git** | Latest | https://git-scm.com/download/win |
| **VS Code** | Latest | https://code.visualstudio.com |

> ⚠️ Pas besoin d'installer Python manuellement — **uv s'en charge tout seul**

---

## ⚡ Étape 1 — Installer uv

Ouvrez **PowerShell en administrateur** :

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Fermez et rouvrez le terminal, puis vérifiez :

```bash
uv --version
# → uv 0.x.x
```

---

## 🗄️ Étape 2 — Créer la base de données PostgreSQL

Ouvrez **pgAdmin** (installé avec PostgreSQL) ou **psql** :

```sql
CREATE DATABASE smartassur_db;
CREATE USER smartassur_user WITH PASSWORD 'smartassur2025';
GRANT ALL PRIVILEGES ON DATABASE smartassur_db TO smartassur_user;
```

> 💡 Notez bien ces 3 infos — vous en aurez besoin dans le `.env`

---

## 📁 Étape 3 — Structure du projet

```
smartassur-backend/
│
├── smartassur/              ← Configuration Django
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── apps/                    ← Applications métier
│   ├── users/               ← Auth, rôles (Admin/Agent/Client/Direction)
│   ├── clients/             ← Dossiers clients (KYC)
│   ├── contrats/            ← Contrats d'assurance
│   ├── paiements/           ← Paiements + score de risque
│   └── demandes/            ← Demandes résiliation/modification
│
├── .env                     ← Variables d'environnement (NE PAS committer)
├── .env.example             ← Template .env (à committer)
├── .gitignore
├── .python-version          ← Généré par uv (fixe la version Python)
├── pyproject.toml           ← Remplace requirements.txt
├── uv.lock                  ← Lock file (à committer)
├── manage.py
└── README.md
```

---

## ⚙️ Étape 4 — Initialiser le projet avec uv

```bash
# 1. Créer le dossier et entrer dedans
mkdir smartassur-backend
cd smartassur-backend

# 2. Initialiser uv + fixer Python 3.11
uv init
uv python pin 3.11
# → Crée pyproject.toml, .python-version, .venv automatiquement

# 3. Installer Django et créer le projet
uv add django
uv run django-admin startproject smartassur .

# 4. Ajouter toutes les dépendances
uv add djangorestframework psycopg2-binary python-decouple
uv add djangorestframework-simplejwt django-cors-headers
uv add pillow reportlab

# 5. Dépendances de développement (tests uniquement)
uv add --dev pytest pytest-django

# 6. Créer les applications Django
mkdir apps
uv run python manage.py startapp users apps/users
uv run python manage.py startapp clients apps/clients
uv run python manage.py startapp contrats apps/contrats
uv run python manage.py startapp paiements apps/paiements
uv run python manage.py startapp demandes apps/demandes
```

> ✅ `uv add` génère automatiquement `pyproject.toml` et `uv.lock`

---

## 📦 pyproject.toml (généré automatiquement par uv)

Après les `uv add`, votre `pyproject.toml` ressemble à :

```toml
[project]
name = "smartassur-backend"
version = "0.1.0"
description = "SmartAssur – Plateforme de Gestion d'Assurance | Force N"
requires-python = ">=3.11"
dependencies = [
    "django>=5.0.6",
    "djangorestframework>=3.15.2",
    "psycopg2-binary>=2.9.9",
    "python-decouple>=3.8",
    "djangorestframework-simplejwt>=5.3.1",
    "django-cors-headers>=4.3.1",
    "pillow>=10.3.0",
    "reportlab>=4.2.0",
]

[tool.uv]
dev-dependencies = [
    "pytest>=8.2.2",
    "pytest-django>=4.8.0",
]
```

---

## 🔐 Étape 5 — Fichier .env

Créez `.env` à la racine :

```env
# Django
SECRET_KEY=your-super-secret-key-change-this-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# PostgreSQL
DB_NAME=smartassur_db
DB_USER=smartassur_user
DB_PASSWORD=smartassur2025
DB_HOST=localhost
DB_PORT=5432

# JWT
JWT_ACCESS_TOKEN_LIFETIME=60
JWT_REFRESH_TOKEN_LIFETIME=7

# CORS (frontend Next.js)
CORS_ALLOWED_ORIGINS=http://localhost:3000
```

Créez `.env.example` (version sans secrets, à committer) :

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DB_NAME=smartassur_db
DB_USER=your_db_user
DB_PASSWORD=your_db_password
DB_HOST=localhost
DB_PORT=5432
JWT_ACCESS_TOKEN_LIFETIME=60
JWT_REFRESH_TOKEN_LIFETIME=7
CORS_ALLOWED_ORIGINS=http://localhost:3000
```

---

## ⚙️ Étape 6 — settings.py

Remplacez `smartassur/settings.py` :

```python
from pathlib import Path
from decouple import config
from datetime import timedelta

BASE_DIR = Path(__file__).resolve().parent.parent

# ── Sécurité ──────────────────────────────────────────────────────────────────
SECRET_KEY = config('SECRET_KEY')
DEBUG = config('DEBUG', default=False, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost').split(',')

# ── Applications ──────────────────────────────────────────────────────────────
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Third-party
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',

    # SmartAssur
    'apps.users',
    'apps.clients',
    'apps.contrats',
    'apps.paiements',
    'apps.demandes',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'smartassur.urls'

TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [],
    'APP_DIRS': True,
    'OPTIONS': {
        'context_processors': [
            'django.template.context_processors.debug',
            'django.template.context_processors.request',
            'django.contrib.auth.context_processors.auth',
            'django.contrib.messages.context_processors.messages',
        ],
    },
}]

WSGI_APPLICATION = 'smartassur.wsgi.application'

# ── Base de données PostgreSQL ────────────────────────────────────────────────
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config('DB_NAME'),
        'USER': config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST': config('DB_HOST', default='localhost'),
        'PORT': config('DB_PORT', default='5432'),
    }
}

# ── Modèle utilisateur personnalisé ──────────────────────────────────────────
# ⚠️ CRITIQUE : doit être défini AVANT la première migration
AUTH_USER_MODEL = 'users.User'

# ── Django REST Framework ─────────────────────────────────────────────────────
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_RENDERER_CLASSES': (
        'rest_framework.renderers.JSONRenderer',
    ),
}

# ── JWT ───────────────────────────────────────────────────────────────────────
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME':  timedelta(minutes=config('JWT_ACCESS_TOKEN_LIFETIME', cast=int, default=60)),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=config('JWT_REFRESH_TOKEN_LIFETIME', cast=int, default=7)),
    'ROTATE_REFRESH_TOKENS':  True,
    'BLACKLIST_AFTER_ROTATION': True,
    'AUTH_HEADER_TYPES': ('Bearer',),
}

# ── CORS ──────────────────────────────────────────────────────────────────────
CORS_ALLOWED_ORIGINS = config('CORS_ALLOWED_ORIGINS', default='http://localhost:3000').split(',')

# ── Internationalisation ──────────────────────────────────────────────────────
LANGUAGE_CODE = 'fr-fr'
TIME_ZONE     = 'Africa/Dakar'
USE_I18N      = True
USE_TZ        = True

# ── Fichiers statiques & media ────────────────────────────────────────────────
STATIC_URL = '/static/'
MEDIA_URL  = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
```

---

## 👤 Étape 7 — Modèle User (apps/users/models.py)

```python
import uuid
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email obligatoire')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'admin')
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):

    class Role(models.TextChoices):
        ADMIN     = 'admin',     'Administrateur'
        AGENT     = 'agent',     'Agent d\'Assurance'
        CLIENT    = 'client',    'Client'
        DIRECTION = 'direction', 'Direction'

    uuid       = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    email      = models.EmailField(unique=True)
    first_name = models.CharField(max_length=100)
    last_name  = models.CharField(max_length=100)
    role       = models.CharField(max_length=20, choices=Role.choices, default=Role.AGENT)
    is_active  = models.BooleanField(default=True)
    is_staff   = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(null=True, blank=True)

    objects = UserManager()

    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        db_table         = 'users'
        verbose_name     = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'

    def __str__(self):
        return f'{self.first_name} {self.last_name} ({self.role})'
```

---

## 🔗 Étape 8 — URLs (smartassur/urls.py)

```python
from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path('admin/', admin.site.urls),

    # Auth JWT
    path('api/auth/login/',   TokenObtainPairView.as_view(),  name='token_obtain_pair'),
    path('api/auth/refresh/', TokenRefreshView.as_view(),     name='token_refresh'),

    # Apps
    path('api/v1/users/',     include('apps.users.urls')),
    path('api/v1/clients/',   include('apps.clients.urls')),
    path('api/v1/contrats/',  include('apps.contrats.urls')),
    path('api/v1/paiements/', include('apps.paiements.urls')),
    path('api/v1/demandes/',  include('apps.demandes.urls')),
]
```

---

## 🗃️ Étape 9 — Migrations et lancement

```bash
# 1. Migrations
uv run python manage.py makemigrations users
uv run python manage.py migrate

# 2. Créer le superutilisateur
uv run python manage.py createsuperuser
# Email    : admin@smartassur.sn
# Password : Admin@2025

# 3. Lancer le serveur
uv run python manage.py runserver
```

Vérifiez que tout fonctionne :
- **API** → http://localhost:8000/api/v1/
- **Admin panel** → http://localhost:8000/admin/

---

## 🧪 Étape 10 — Tests avec pytest

Créez `pytest.ini` à la racine :

```ini
[pytest]
DJANGO_SETTINGS_MODULE = smartassur.settings
python_files = tests.py test_*.py *_test.py
```

```bash
# Lancer les tests
uv run pytest

# Avec détails
uv run pytest -v

# Un fichier spécifique
uv run pytest apps/users/tests.py -v
```

---

## 🧪 Étape 11 — Tester avec Postman

### Login
```
POST http://localhost:8000/api/auth/login/
Content-Type: application/json

{
    "email": "admin@smartassur.sn",
    "password": "Admin@2025"
}
→ { "access": "eyJ...", "refresh": "eyJ..." }
```

### Requête authentifiée
```
GET http://localhost:8000/api/v1/clients/
Authorization: Bearer eyJ...
```

> 💡 Dans Postman : créez un **Environment** `SmartAssur Local` avec les variables `base_url` et `token` pour partager la config avec l'équipe via **Postman Team Workspace**.

---

## 🐙 Étape 12 — GitHub

### .gitignore

```gitignore
# Python
__pycache__/
*.py[cod]
*.pyo

# uv — NE PAS ignorer pyproject.toml ni uv.lock
.venv/

# Variables d'environnement (JAMAIS commit)
.env

# Django
*.log
media/
staticfiles/

# VS Code
.vscode/

# OS
.DS_Store
Thumbs.db
```

> ✅ **Committer** : `pyproject.toml`, `uv.lock`, `.env.example`
> ❌ **Ne jamais committer** : `.env`, `.venv/`

### Initialiser et pousser

```bash
git init
git add .
git commit -m "feat: initialisation SmartAssur Django + PostgreSQL + uv"

# Sur github.com → New repository → smartassur-backend (Private)
git remote add origin https://github.com/VOTRE-ORG/smartassur-backend.git
git branch -M main
git push -u origin main

# Créer la branche develop
git checkout -b develop
git push origin develop
```

### Convention de commits

```bash
feat:     ajouter le modèle Client
fix:      corriger validation email UserSerializer
docs:     mettre à jour README
refactor: simplifier calcul score de risque
test:     ajouter tests unitaires PaiementView
chore:    mettre à jour pyproject.toml
```

---

## 👥 Pour les autres membres (après clone)

```bash
# 1. Cloner
git clone https://github.com/VOTRE-ORG/smartassur-backend.git
cd smartassur-backend

# 2. Une seule commande — uv lit uv.lock et installe tout
uv sync
# → Python 3.11 + toutes les dépendances exactes

# 3. Copier et remplir le .env
copy .env.example .env
# Modifier .env avec ses propres infos BDD

# 4. Créer sa BDD locale dans pgAdmin
# → smartassur_db

# 5. Migrer et lancer
uv run python manage.py migrate
uv run python manage.py runserver
```

**C'est tout.** Grâce à `uv.lock`, tout le monde a exactement le même environnement.

---

## 🌿 Workflow Git en équipe

```bash
# Toujours partir de develop à jour
git checkout develop
git pull origin develop

# Créer sa branche
git checkout -b feature/ma-feature

# Répartition suggérée par membre :
# feature/models-et-auth        ← membre 1 (Chef projet)
# feature/api-clients           ← membre 2 (Dev backend)
# feature/api-contrats          ← membre 3 (Dev backend)
# feature/api-paiements-score   ← membre 4 (Data analyst)
# feature/api-demandes-docs     ← membre 5 (Dev frontend)

# Travailler et committer
git add .
git commit -m "feat: description"
git push origin feature/ma-feature

# Pull Request sur GitHub → develop
# Un autre membre relit → approuve → merge
```

---

## 📌 Cheat sheet uv

```bash
uv sync                          # installer tout (après clone)
uv add <package>                 # ajouter une dépendance
uv add --dev <package>           # dépendance de dev uniquement
uv remove <package>              # supprimer une dépendance
uv run python manage.py <cmd>    # lancer une commande Django
uv run pytest                    # lancer les tests
uv python pin 3.11               # fixer la version Python
```

---

## ✅ Checklist de démarrage

- [ ] uv installé (`uv --version` fonctionne)
- [ ] PostgreSQL installé et service démarré
- [ ] BDD `smartassur_db` créée dans pgAdmin
- [ ] `uv sync` sans erreur
- [ ] Fichier `.env` rempli depuis `.env.example`
- [ ] `uv run python manage.py migrate` sans erreur
- [ ] `uv run python manage.py runserver` → http://localhost:8000/admin/ OK
- [ ] Repo GitHub créé, `main` et `develop` poussés
- [ ] Autres membres ont cloné → `uv sync` → serveur tourne

---

*SmartAssur – Force N | Sénégal | v2.0*