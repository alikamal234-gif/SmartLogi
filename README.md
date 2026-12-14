# SmartLogi — Delivery Management System (SDMS)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-ORM-red)
![Alembic](https://img.shields.io/badge/Alembic-Migrations-blue)

## Présentation

**SmartLogi Delivery Management System (SDMS)** est un projet d'API REST destiné à centraliser et automatiser la gestion des livraisons de colis au Maroc.

SmartLogi utilise actuellement Excel et des documents papier pour gérer ses opérations logistiques. Cette organisation entraîne des erreurs de saisie, des pertes de données, des retards et un manque de visibilité sur le suivi des colis.

Le projet vise à remplacer ce fonctionnement par une solution backend structurée, permettant de gérer les demandes de livraison, d'affecter les colis aux livreurs, de contrôler leur cycle de vie et de garantir la traçabilité des opérations.

> Statut : projet en cours de développement. Les fonctionnalités, routes et commandes ci-dessous décrivent le périmètre et la configuration cibles ; elles seront validées au fur et à mesure de l'implémentation.

## Objectifs

- Centraliser les données logistiques dans une base PostgreSQL.
- Garantir une affectation des colis conforme aux zones de livraison.
- Contrôler les transitions de statut et les règles métier.
- Assurer la traçabilité et l'atomicité des opérations.
- Faciliter la recherche, le filtrage, le tri et la pagination.
- Appliquer les principes de la programmation orientée objet, SOLID et une Clean Architecture légère.

## Acteurs et fonctionnalités

| Acteur | Fonctionnalités principales |
|---|---|
| Gestionnaire logistique | Gérer les zones, livreurs, clients et destinataires ; affecter et réaffecter les colis ; modifier ou supprimer les colis selon leur statut ; consulter les listes et historiques. |
| Client expéditeur | Créer une demande de livraison ; consulter ses colis en cours et livrés avec filtres et pagination. |
| Livreur | Consulter ses colis assignés ; faire avancer leur statut ; ajouter un commentaire ; déposer une preuve de livraison. |
| Destinataire | Consulter le statut et l'historique d'un colis à partir de son numéro de suivi. |

### Fonctionnalités prévues

- **Gestion des référentiels :** CRUD des zones, livreurs, clients expéditeurs et destinataires, avec contraintes d'intégrité.
- **Gestion des colis :** création, numéro de suivi automatique et unique, modification contrôlée, suppression et gestion des priorités.
- **Affectation :** affectation et réaffectation à un livreur de la même zone ; annulation automatique si la zone du colis change.
- **Livraison :** transitions de statut strictes et dépôt d'une preuve de livraison (JPEG, PNG ou PDF, 5 Mo maximum).
- **Traçabilité :** historique de création, transitions, affectations et annulations d'affectation ; transactions SQLAlchemy.
- **Consultation :** recherche par mot-clé, filtres, tri, pagination et tracking par numéro de suivi.
- **Gestion des erreurs :** exceptions métier personnalisées, handlers globaux et journalisation des erreurs techniques.

L'authentification et le frontend sont hors périmètre de cette phase. Les acteurs sont identifiés par leurs identifiants dans les URL ; ce mécanisme ne constitue pas une authentification sécurisée.

## Cycle de vie d'un colis

```mermaid
stateDiagram-v2
    [*] --> CREE
    CREE --> COLLECTE : Livreur assigné
    COLLECTE --> EN_STOCK
    EN_STOCK --> EN_TRANSIT
    EN_TRANSIT --> LIVRE : Preuve obligatoire
    LIVRE --> [*]
```

| Statut | Description |
|---|---|
| `CREE` | Demande de livraison enregistrée, colis non collecté. |
| `COLLECTE` | Colis récupéré par le livreur. |
| `EN_STOCK` | Colis placé en stock. |
| `EN_TRANSIT` | Colis en cours de livraison. |
| `LIVRE` | Colis remis au destinataire avec une preuve de livraison. |

### Règles métier principales

- Un colis est créé au statut `CREE`, sans livreur, avec un numéro de suivi unique et non modifiable (ex. `SL-2026-000123`).
- Le client expéditeur, le destinataire et la zone doivent exister. Le poids en kilogrammes doit être strictement positif, avec deux décimales.
- L'affectation est autorisée uniquement aux statuts `CREE`, `COLLECTE` et `EN_STOCK`, vers un livreur de la zone du colis.
- Seul le livreur assigné peut faire avancer le statut ; aucun retour ni saut d'étape n'est autorisé.
- La preuve est déposée uniquement en `EN_TRANSIT` par le livreur assigné. Un nouveau dépôt remplace l'ancien. Le passage à `LIVRE` exige une preuve.
- La description, le poids, la ville, le destinataire et la zone sont modifiables uniquement en `CREE`. La priorité (`BASSE`, `NORMALE`, `HAUTE`) est modifiable jusqu'à la livraison.
- Modifier la zone d'un colis affecté annule son affectation. Un colis est supprimable uniquement en `CREE`, avec son historique.
- Un colis livré ne peut plus être modifié. Le statut, le numéro de suivi, le client et la date de création ne peuvent pas être modifiés via une mise à jour générale.
- Les référentiels liés à un colis ne peuvent pas être supprimés. Une zone ayant des livreurs ne peut pas être supprimée non plus. La zone d'un livreur ne change que s'il n'a aucun colis non livré.
- Les événements requis et les opérations sur le colis sont enregistrés dans la même transaction ; en cas d'échec, un rollback annule l'ensemble.

## Stack technique

| Technologie | Utilisation |
|---|---|
| Python | Langage de développement |
| FastAPI | API REST et injection de dépendances |
| PostgreSQL | Base de données relationnelle |
| SQLAlchemy 2.x | ORM, sessions et transactions |
| Alembic | Migrations de la base de données |
| Pydantic / Pydantic Settings | Validation et configuration |
| Psycopg | Pilote PostgreSQL |
| Uvicorn | Serveur ASGI |
| Pytest / HTTPX | Tests unitaires et d'intégration |
| Swagger UI | Documentation interactive des endpoints |
| Git / GitHub / Jira | Versionnement et gestion du projet |

## Architecture

Le projet repose sur un **monolithe modulaire par fonctionnalité**, organisé selon une Clean Architecture légère.

```mermaid
flowchart TD
    A[Client / Swagger] --> B[Router FastAPI]
    B --> C[Contrat Service abstrait]
    C -. implémenté par .-> D[Service Implementation]
    D --> E[Repository]
    E --> F[SQLAlchemy]
    F --> G[(PostgreSQL)]
```

| Composant | Responsabilité |
|---|---|
| `router.py` | Exposer les endpoints HTTP, sans logique métier. |
| `schemas.py` | Définir les entrées et sorties Pydantic. |
| `models.py` | Définir les entités SQLAlchemy et leurs relations. |
| `mapper.py` | Transformer les modèles en schémas et inversement, selon le besoin. |
| `service.py` | Définir le contrat abstrait des services. |
| `service_impl.py` | Implémenter les règles métier et coordonner les transactions. |
| `repository.py` | Exécuter les opérations de persistance, sans logique métier. |
| `exceptions.py` | Définir les exceptions métier du module. |
| `dependencies.py` | Construire les repositories et services avec `Depends()`. |

Les modules communiquent via leurs services. Les sessions, repositories et services sont construits par requête. Les repositories ne réalisent pas de commit indépendant lorsqu'une opération métier doit être atomique.

### Structure cible du projet

```text
smartlogi/
├── app/
│   ├── main.py
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── exceptions.py
│   │   ├── exception_handlers.py
│   │   ├── pagination.py
│   │   └── logger.py
│   └── modules/
│       ├── zones/
│       ├── livreurs/
│       ├── expediteurs/
│       ├── destinataires/
│       ├── colis/
│       └── historique/
├── alembic/
├── tests/
├── uploads/
├── .env.example
├── .gitignore
├── alembic.ini
├── requirements.txt
└── README.md
```

## Modèle de données

```mermaid
erDiagram
    ZONE ||--o{ LIVREUR : regroupe
    ZONE ||--o{ COLIS : dessert
    CLIENT_EXPEDITEUR ||--o{ COLIS : expedie
    DESTINATAIRE ||--o{ COLIS : recoit
    LIVREUR o|--o{ COLIS : livre
    COLIS ||--o{ HISTORIQUE_LIVRAISON : possede
```

| Entité | Rôle |
|---|---|
| `Zone` | Zone de livraison et code postal unique. |
| `Livreur` | Agent de livraison appartenant à une seule zone. |
| `ClientExpediteur` | Client qui crée une demande de livraison ; email unique. |
| `Destinataire` | Personne qui reçoit le colis. |
| `Colis` | Demande de livraison, statut, priorité, suivi et preuve éventuelle. |
| `HistoriqueLivraison` | Événements de traçabilité associés au colis. |

## API REST — Routes proposées

Les routes ci-dessous sont une proposition de conception, à synchroniser avec Swagger lors du développement.

### Référentiels

Les cinq opérations CRUD sont prévues pour `/zones`, `/livreurs`, `/clients` et `/destinataires`.

| Méthode | Route (exemple) | Description |
|---|---|---|
| POST | `/zones` | Créer une zone |
| GET | `/zones` | Lister les zones |
| GET | `/zones/{id}` | Consulter une zone |
| PATCH | `/zones/{id}` | Modifier une zone |
| DELETE | `/zones/{id}` | Supprimer une zone si autorisé |

### Colis, livraison et suivi

| Méthode | Route | Description |
|---|---|---|
| POST | `/clients/{id}/colis` | Créer une demande de livraison |
| GET | `/colis` | Rechercher, filtrer, trier et paginer les colis |
| GET | `/colis/{id}` | Consulter un colis |
| PATCH | `/colis/{id}` | Modifier un colis |
| DELETE | `/colis/{id}` | Supprimer un colis non collecté |
| PATCH | `/colis/{id}/priorite` | Modifier la priorité |
| PUT | `/colis/{id}/affectation` | Affecter ou réaffecter un livreur |
| GET | `/clients/{id}/colis` | Consulter les colis d'un expéditeur |
| GET | `/livreurs/{id}/colis` | Consulter les colis assignés à un livreur |
| PATCH | `/livreurs/{id}/colis/{colis_id}/statut` | Faire avancer le statut |
| PUT | `/livreurs/{id}/colis/{colis_id}/preuve` | Déposer ou remplacer une preuve |
| GET | `/colis/{id}/historique` | Consulter l'historique complet |
| GET | `/tracking/{numero_suivi}` | Suivre un colis |

### Exemple de filtrage

```http
GET /colis?statut=EN_TRANSIT&ville=Tanger&page=1&size=10&sort_by=date_creation&order=desc
```

### Gestion des exceptions

| Code HTTP | Cas d'utilisation |
|---|---|
| `400` | Requête incorrecte, si applicable |
| `403` | Livreur non assigné au colis |
| `404` | Ressource introuvable |
| `409` | Conflit d'unicité, transition invalide ou opération interdite |
| `422` | Données ou fichier invalides, livreur hors zone, preuve manquante |
| `500` | Erreur technique interne, journalisée sans exposer les détails |

## Installation et lancement (configuration cible)

### Prérequis

- Python 3.11 ou supérieur (version proposée).
- PostgreSQL installé et démarré.
- Git.

Depuis la racine du dépôt cloné :

```bash
python -m venv .venv
```

Activer l'environnement virtuel :

```bash
# Linux / macOS
source .venv/bin/activate
```

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Installer les dépendances lorsque `requirements.txt` est disponible :

```bash
pip install -r requirements.txt
```

Créer la base de données dans PostgreSQL :

```sql
CREATE DATABASE smartlogi_db;
```

Créer un fichier `.env` à partir de `.env.example` et renseigner la configuration locale :

```dotenv
APP_NAME=SmartLogi
APP_ENV=development
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/smartlogi_db
```

Ne jamais versionner le fichier `.env` contenant les identifiants réels.

Lorsque la configuration Alembic et les migrations sont en place :

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

| Service | URL locale |
|---|---|
| API | http://127.0.0.1:8000 |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |

### Tests

Une fois les tests implémentés, les exécuter avec une base PostgreSQL dédiée aux tests :

```bash
pytest -v
```

La suite de tests doit notamment vérifier les CRUD, contraintes d'unicité, transitions, affectations, preuves de livraison, filtres et rollback des transactions.

## Gestion du projet

| Information | Détail |
|---|---|
| Organisation | Projet individuel |
| Début | 14 décembre 2026 |
| Deadline | 18 décembre 2026 |
| Charge estimée | 80 heures |
| Backlog | 8 Epics et 48 tickets |

[Jira — Backlog SmartLogi](https://alikamal0675.atlassian.net/jira/software/projects/SMAR/boards/565/backlog)

## Auteur

**Ali Kamal** — Développeur Full Stack & IA

Projet pédagogique — SmartLogi Delivery Management System.
