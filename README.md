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

> Une fois le serveur démarré, ouvrez [Swagger UI](http://127.0.0.1:8000/docs) pour tester les routes. Consultez les [étapes d'installation](#installation-et-lancement) pour préparer la base.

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

### Fonctionnalités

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
| Pydantic / python-dotenv | Validation et chargement de la configuration |
| Pillow / pypdf | Vérification du contenu des preuves de livraison |
| Psycopg | Pilote PostgreSQL |
| Uvicorn | Serveur ASGI |
| Pytest / TestClient | Tests unitaires et d'intégration |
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

Les modules communiquent via leurs services. Les sessions, repositories et services sont construits par requête. Les repositories ne réalisent pas de commit indépendant lorsqu'une opération métier doit être atomique.

### Structure du projet

Les six modules utilisent la même structure. Les fichiers de migration sont regroupés dans `alembic/`.

```text
SmartLogi/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── exceptions.py
│   │   ├── exception_handlers.py
│   │   ├── logger.py
│   │   ├── schemas.py
│   │   └── pagination.py
│   └── modules/
│       ├── __init__.py
│       ├── zones/
│       ├── livreurs/
│       ├── expediteurs/
│       ├── destinataires/
│       ├── colis/
│       │   └── enums.py        # En plus des fichiers communs
│       └── historique/
├── alembic/
│   ├── versions/
│   ├── env.py
│   ├── script.py.mako
│   └── README
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── unit/
│   └── integration/
├── uploads/
│   └── preuves/
├── venv/                       # Environnement local, non versionné
├── .env                        # Configuration locale, non versionnée
├── .env.example
├── .gitignore
├── alembic.ini
├── requirements.txt
└── README.md
```

Le module `zones/` illustre la structure commune. Les fichiers `references.py` de `colis/` et `livreurs/` permettent de vérifier les liens entre les ressources sans créer de dépendance circulaire. Le module `colis/` contient aussi `enums.py` et `proof.py`.

```text
zones/
├── __init__.py
├── models.py
├── schemas.py
├── mapper.py
├── repository.py
├── service.py
├── service_impl.py
├── exceptions.py
├── dependencies.py
└── router.py
```

### 1. Point d'entrée — `app/`

| Fichier / dossier | Rôle | Exemple dans SmartLogi |
|---|---|---|
| `app/` | Package principal de l'application FastAPI. | Contient le point d'entrée, le core et les modules. |
| `app/__init__.py` | Identifie `app` comme package Python classique. Peut rester vide. | Permet des imports comme `from app.core.database import Base`. |
| `app/main.py` | Crée l'instance `FastAPI`, enregistre les routers et les handlers globaux. Configure les métadonnées Swagger. | `app.include_router(zone_router)` ; lancement avec `uvicorn app.main:app --reload`. Aucune règle métier dans ce fichier. |

### 2. Composants partagés — `app/core/`

Le core contient les mécanismes techniques transversaux. Il ne contient pas les règles spécifiques aux zones, livreurs ou colis.

| Fichier | Rôle | Exemple dans SmartLogi |
|---|---|---|
| `__init__.py` | Identifie le package `core`. | Peut rester vide. |
| `config.py` | Charge les variables du fichier `.env` avec python-dotenv. | `DATABASE_URL`, `APP_NAME`, `UPLOAD_DIR` et limite de 5 Mo par preuve. |
| `schemas.py` | Définit la réponse d'erreur et la validation partagée des modifications partielles. | Un PATCH vide ou contenant une valeur nulle est refusé. |
| `database.py` | Configure le moteur SQLAlchemy, `Base`, la fabrique de sessions et `get_db()`. | Une session PostgreSQL partagée par requête, fermée à la fin de celle-ci. Les transactions métier sont coordonnées dans les services. |
| `exceptions.py` | Définit la classe de base `SDMSException` et les informations communes aux erreurs métier. | Code d'erreur, message et statut HTTP associés à une exception. |
| `exception_handlers.py` | Enregistre les handlers globaux qui convertissent les exceptions en réponses HTTP homogènes. | Une exception de conflit retourne 409 ; une erreur technique est journalisée et retourne 500 sans détails internes. |
| `logger.py` | Configure la journalisation Python : niveaux, format et sorties. | Enregistrer une erreur SQLAlchemy côté serveur sans exposer les identifiants de connexion. |
| `pagination.py` | Fournit les schémas, paramètres et utilitaires génériques de pagination. | Valider `page` et `size`, calculer les métadonnées `total` et `total_pages` ; les repositories effectuent les requêtes de comptage et de sélection. |

### 3. Modules métier — `app/modules/`

`app/modules/__init__.py` identifie le package contenant les fonctionnalités métier. Chaque module regroupe ses propres couches pour éviter de disperser une fonctionnalité dans plusieurs dossiers techniques.

| Module | Responsabilité métier | Exemple |
|---|---|---|
| `zones/` | Gestion des zones et des codes postaux uniques ; protection des zones référencées. | Créer la zone Tanger et empêcher sa suppression si elle possède des livreurs ou des colis. |
| `livreurs/` | CRUD des livreurs, rattachement à une zone et contrôle du changement de zone. | Refuser le changement de zone d'un livreur ayant des colis non livrés. |
| `expediteurs/` | CRUD des clients expéditeurs, unicité de leur email et protection des clients liés aux colis. | Enregistrer un commerçant qui souhaite envoyer un colis. |
| `destinataires/` | CRUD des personnes destinataires et contrôle des suppressions. | Enregistrer le destinataire d'un colis à Tanger. |
| `colis/` | Création, suivi, affectation, priorité, transitions de statut et preuve de livraison. | Affecter un colis à un livreur de la même zone et refuser un passage direct de CREE à LIVRE. |
| `historique/` | Enregistrement et consultation des événements de livraison, sans modification directe. | Ajouter une ligne lors d'une affectation ou d'un changement de statut. |

#### Rôle détaillé des fichiers communs à chaque module

| Fichier | Responsabilité | Exemple concret dans `zones/` |
|---|---|---|
| `__init__.py` | Identifie le module comme package Python ; peut rester vide. | `app.modules.zones` devient un package explicite. |
| `models.py` | Décrit les entités persistantes SQLAlchemy : tables, colonnes, types, clés et contraintes. | Classe `Zone` avec `id`, `nom` et `code_postal` unique. |
| `schemas.py` | Définit et valide les données d'entrée et de sortie avec Pydantic. | `ZoneCreate`, `ZoneUpdate` et `ZoneResponse`. Les validations de format sont ici ; les règles nécessitant la base sont dans le service. |
| `mapper.py` | Transforme les schémas Pydantic en objets ORM et les objets ORM en schémas de réponse, selon le besoin. | Convertir `ZoneCreate` en `Zone`, puis la zone enregistrée en `ZoneResponse`. |
| `repository.py` | Encapsule les requêtes de persistance SQLAlchemy : lecture, insertion, mise à jour, suppression, recherche et comptage. | `get_by_id()`, `get_by_code_postal()`, `create()` ; aucune décision métier ni commit indépendant. |
| `service.py` | Définit le contrat abstrait du service avec `ABC` et `@abstractmethod`. | `ZoneService` déclare les opérations `create_zone()`, `get_zone()`, `update_zone()` et `delete_zone()`. |
| `service_impl.py` | Implémente le contrat, applique les règles métier et coordonne les opérations et transactions. | Vérifier qu'un code postal est disponible avant insertion ; refuser la suppression d'une zone utilisée. |
| `exceptions.py` | Définit les exceptions métier propres au module, héritant de `SDMSException`. | `ZoneNotFoundException`, `CodePostalAlreadyExistsException` et `ZoneDeletionNotAllowedException` (noms proposés). |
| `dependencies.py` | Assemble la session, le repository et le service à l'aide de `Depends()`. | `get_zone_repository()` reçoit la session ; `get_zone_service()` reçoit le repository et fournit le service au router. |
| `router.py` | Déclare les endpoints REST avec `APIRouter`, les codes de succès et les schémas de réponse. Délègue les opérations au service. | `POST /zones`, `GET /zones/{id}`, `PATCH /zones/{id}`, `DELETE /zones/{id}`. |

> `service.py` décrit **ce que le service doit faire** ; `service_impl.py` définit **comment il le fait**. Le repository sait interroger la base mais ne décide pas si une opération est autorisée. Le router reçoit et retourne des données HTTP sans porter les règles métier.

#### Fichier supplémentaire — `app/modules/colis/enums.py`

Ce fichier centralise les valeurs autorisées.

- `Statut` : `CREE`, `COLLECTE`, `EN_STOCK`, `EN_TRANSIT`, `LIVRE`.
- `Priorite` : `BASSE`, `NORMALE`, `HAUTE`.

Ces valeurs peuvent être réutilisées dans les modèles SQLAlchemy et les schémas Pydantic. Le contrôle de l'ordre des transitions reste une règle métier du service ; l'enum seule ne garantit pas cet ordre.

### 4. Migrations — `alembic/`

| Fichier / dossier | Rôle |
|---|---|
| `alembic/` | Dossier de gestion de l'évolution du schéma PostgreSQL. Généré avec `alembic init alembic`. |
| `alembic/env.py` | Configure l'environnement de migration, la connexion depuis `DATABASE_URL` et `target_metadata` à partir de `Base.metadata`. Importe les modèles nécessaires à l'autogénération. |
| `alembic/versions/` | Contient les scripts versionnés des migrations avec `upgrade()` et `downgrade()`. Exemple : création des tables, ajout d'une clé étrangère ou d'une contrainte UNIQUE. |
| `alembic/script.py.mako` | Modèle utilisé par Alembic pour générer les nouveaux scripts de migration. |
| `alembic/README` | Fichier d'information généré avec le modèle Alembic standard. |
| `alembic.ini` | Configuration d'Alembic (emplacement des scripts, paramètres de journalisation). L'URL réelle est chargée depuis l'environnement, sans secret en clair dans le dépôt. |

Les modifications des modèles doivent être accompagnées de migrations vérifiées, puis appliquées avec `alembic upgrade head`.

### 5. Tests — `tests/`

| Fichier / dossier | Rôle |
|---|---|
| `tests/` | Regroupe la suite de tests automatisés. |
| `tests/__init__.py` | Identifie le package de tests ; peut rester vide. |
| `tests/conftest.py` | Prépare le client HTTP, une base isolée, des données de livraison et un dossier temporaire pour les preuves. |
| `tests/unit/` | Vérifie le contenu des photos et la cohérence de leur format. |
| `tests/integration/` | Teste les routes, les transitions, les preuves, les filtres et le rollback lors d'une panne simulée. |

### 6. Stockage des preuves — `uploads/`

| Dossier | Rôle |
|---|---|
| `uploads/` | Stockage local des fichiers reçus par l'API ; aucun frontend n'est nécessaire. |
| `uploads/preuves/` | Contient les preuves JPEG, PNG ou PDF associées aux colis. Le service valide le livreur, le statut, le format et la taille (5 Mo maximum). |

PostgreSQL conserve le chemin de la preuve dans `chemin_preuve_livraison`. Le service supprime l'ancien fichier après la validation de la transaction. Si celle-ci échoue, il retire le nouveau fichier et conserve le précédent. Le dossier `uploads/preuves/` est ignoré par Git.

### 7. Fichiers à la racine

| Fichier / dossier | Rôle |
|---|---|
| `venv/` (ou `.venv/`) | Environnement virtuel Python isolant les dépendances du projet. Généré avec `python -m venv venv`, non versionné. |
| `.env` | Configuration locale et secrets, notamment `DATABASE_URL`. Ne jamais commiter ce fichier. |
| `.env.example` | Modèle de configuration partageable, avec des valeurs d'exemple sans secrets réels. |
| `.gitignore` | Exclut les secrets, environnements virtuels, caches Python, fichiers temporaires et preuves de livraison du suivi Git. |
| `requirements.txt` | Liste les dépendances Python nécessaires à l'installation reproductible du projet. |
| `README.md` | Présente le projet, son architecture, ses fonctionnalités, ses règles métier et les instructions d'installation. |

### 8. Exemple de circulation d'une requête

Lorsqu'un gestionnaire crée une zone avec `POST /zones` :

```json
{
  "nom": "Tanger",
  "code_postal": "90000"
}
```

```mermaid
sequenceDiagram
    participant C as Client HTTP
    participant R as Router
    participant D as Dependencies
    participant S as ServiceImpl
    participant M as Mapper
    participant P as Repository
    participant DB as PostgreSQL
    C->>R: POST /zones
    Note over R: Validation Pydantic du corps
    R->>D: Résolution Depends()
    D-->>R: ZoneService et session
    R->>S: create(schema)
    S->>M: to_model(schema)
    M-->>S: Zone
    S->>P: save(zone)
    P->>DB: INSERT / flush
    alt Code postal disponible
        S->>M: to_response(zone)
        M-->>S: ZoneResponse
        S->>DB: COMMIT
        S-->>R: ZoneResponse
        R-->>C: HTTP 201
    else Code postal déjà utilisé
        DB-->>S: IntegrityError
        S->>DB: ROLLBACK
        S-->>R: Exception métier
        Note over R: Handler global
        R-->>C: HTTP 409
    end
```

La contrainte UNIQUE en base protège le code postal même en cas de requêtes simultanées.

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

## API REST

### Référentiels

Les cinq opérations suivantes sont disponibles pour `/zones`, `/livreurs`, `/clients` et `/destinataires`. Un `PATCH` ne contient que les champs à modifier.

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

### Exemple de livraison dans Swagger

1. Créez une zone, un client, un destinataire et un livreur de cette zone. Pour cet exemple, chacun a l'identifiant `1`.
2. Envoyez ce corps à `POST /clients/1/colis`. L'identifiant du client vient de l'URL.

```json
{
  "description": "Livres",
  "poids": "2.30",
  "priorite": "HAUTE",
  "ville_destination": "Tanger",
  "id_destinataire": 1,
  "id_zone": 1
}
```

3. Conservez le numéro de suivi et l'identifiant du colis. Si ce dernier vaut `1`, envoyez `{"id_livreur": 1}` à `PUT /colis/1/affectation`.
4. Appelez `PATCH /livreurs/1/colis/1/statut` avec `{"statut": "COLLECTE", "commentaire": "Pris en charge"}`, puis avec `{"statut": "EN_STOCK"}` et enfin `{"statut": "EN_TRANSIT"}`.
5. Choisissez un JPEG, un PNG ou un PDF de 5 Mo maximum dans le champ `file` de `PUT /livreurs/1/colis/1/preuve`. Envoyez ensuite `{"statut": "LIVRE"}` sur la route du statut.
6. Retrouvez le statut et les événements avec `GET /tracking/{numero_suivi}`.

### Exemples de filtrage

```http
GET /colis?statut=EN_TRANSIT&ville=Tanger&page=1&size=10&sort_by=date_creation&order=desc
GET /colis?id_zone=1&id_livreur=1&priorite=HAUTE
GET /clients/1/colis?en_cours=false
GET /livreurs/1/colis?ville=Tanger&priorite=HAUTE
GET /clients?keyword=Alami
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

## Installation et lancement

### Prérequis

- Python 3.11 ou supérieur.
- PostgreSQL installé et démarré.
- Git.

Depuis la racine du dépôt cloné :

```bash
python -m venv venv
```

Activer l'environnement virtuel :

```bash
# Linux / macOS
source venv/bin/activate
```

```powershell
# Windows PowerShell
.\venv\Scripts\Activate.ps1
```

Installer les dépendances dans l'environnement actif.

```bash
python -m pip install -r requirements.txt
```

Créer la base de données dans PostgreSQL :

```sql
CREATE DATABASE smartlogi_db;
```

Créer un fichier `.env` à partir de `.env.example` et renseigner la configuration locale :

```dotenv
APP_NAME=SmartLogi
UPLOAD_DIR=uploads/preuves
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/smartlogi_db
```

Ne jamais versionner le fichier `.env` contenant les identifiants réels.

Appliquer les migrations puis démarrer l'API depuis la racine du projet.

```bash
python -m alembic upgrade head
python -m uvicorn app.main:app --reload
```

| Service | URL locale |
|---|---|
| API | http://127.0.0.1:8000 |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |

### Tests

Par défaut, les tests utilisent SQLite en mémoire avec les clés étrangères activées. Ils fonctionnent sans fichier `.env`.

```bash
python -m pytest -q
```

Pour tester sur PostgreSQL, indiquez une base de test existante dans `TEST_DATABASE_URL`. Chaque test crée un schéma isolé dans une transaction annulée à la fin. Le compte doit pouvoir créer un schéma.

```powershell
$env:TEST_DATABASE_URL = "postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/smartlogi_test"
python -m pytest -q
```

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
