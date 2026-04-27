# SmartAssur — Plateforme Intelligente de Gestion d'Assurance

## 🌍 URLs de Production
- **Frontend** : https://smartassur.vercel.app
- **Backend API** : https://smartassur-backend.onrender.com
- **Admin Django** : https://smartassur-backend.onrender.com/admin

## 📋 Description
SmartAssur est une plateforme SaaS de gestion d'assurance développée pour le marché sénégalais.

Fonctionnalités principales :
- Gestion des clients (KYC, photos, score de risque)
- Gestion des contrats d'assurance
- Suivi des paiements (Wave, Orange Money, espèces)
- Algorithme de scoring de risque automatique
- Dashboard analytics avec graphiques
- Export CSV (côté frontend via `ExportService`) et rapports PDF (côté backend)
- Gestion des demandes clients
- Audit logs complet
- 4 rôles : Admin, Agent, Direction, Client

> Le rôle **Client** est préparé pour la V2 (portail client en self-service).

## 🛠️ Stack Technique
- **Backend** : Django 5 + Django REST Framework
- **Base de données** : PostgreSQL
- **Auth** : JWT (SimpleJWT) + RBAC
- **Gestionnaire de paquets** : uv
- **Déploiement** : Render.com

## 🚀 Installation locale

### Prérequis
- Python 3.11+
- PostgreSQL 16+
- uv

### Installation

```bash
# Cloner le repo
git clone https://github.com/abdoulaye-dev/smartassur-backend.git
cd smartassur-backend

# Installer les dépendances
uv sync

# Configurer l'environnement
cp .env.example .env
# Éditer .env avec vos valeurs

# Migrations
uv run python manage.py migrate

# Créer un superuser
uv run python manage.py createsuperuser

# Lancer le serveur
uv run python manage.py runserver
```

## 🔑 Comptes de test

| Rôle | Email |
|------|-------|
| Admin | admin@smartassur.sn |
| Agent | agent.moussa@smartassur.sn |
| Direction | direction@smartassur.sn |

> Les mots de passe sont disponibles dans les variables d'environnement Render (`ADMIN_PASSWORD`) ou à demander à l'administrateur.

## 📡 API Endpoints principaux

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/api/auth/login/` | Authentification JWT |
| GET | `/api/v1/clients/` | Liste clients |
| GET | `/api/v1/contrats/` | Liste contrats |
| GET | `/api/v1/paiements/` | Liste paiements |
| GET | `/api/v1/analytics/kpis/` | KPIs dashboard |
| GET | `/api/v1/analytics/rapport-mensuel/` | Rapport PDF |

## 🔒 Sécurité
- Rate limiting : 5 tentatives/min par IP
- JWT : Access 30min, Refresh 7 jours avec rotation
- Validation MIME des uploads
- Headers de sécurité (XSS, CSP, HSTS)
- Audit logs avec IP et User-Agent

## 🧪 Tests

```bash
uv run python manage.py test
```

## 👥 Équipe
Développé par Force N — Certification Dev Logiciel Python
