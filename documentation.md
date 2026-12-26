# SmartLogi — Guide des fichiers et des fonctions

Ce guide explique les ajouts et les modifications apportés à l’API de livraison. Pour retrouver une règle métier, choisissez un module dans le sommaire. Cliquez sur un fichier pour l’ouvrir ou sur une fonction pour accéder à sa définition dans le code.

Les décomptes du sommaire décrivent les ajouts de la première version. Pour la partie 2, consultez les [comptes et le chatbot](#comptes-et-chatbot), le [diagramme de classes](diagrams/classes.md) et les [instructions de démarrage](README.md#installation-et-lancement).

## Sommaire

| Section | Contenu | Fichiers | Fonctions |
|---|---|---:|---:|
| [Configuration](#configuration) | Paramètres, bibliothèques et enregistrement des routes FastAPI | 5 | 0 |
| [Core](#core) | Accès à la base de données, erreurs communes et pagination | 4 | 2 |
| [Zones](#zones) | Codes postaux et conditions de suppression | 7 | 17 |
| [Livreurs](#livreurs) | Recherche des livreurs et changement de zone | 8 | 21 |
| [Clients](#clients) | Gestion des expéditeurs et unicité de l’adresse e-mail | 6 | 17 |
| [Destinataires](#destinataires) | Coordonnées des personnes qui reçoivent les colis | 6 | 17 |
| [Colis](#colis) | Création, affectation, statuts, preuve de livraison et suivi | 8 | 43 |
| [Historique](#historique) | Enregistrement et consultation des événements | 4 | 7 |
| [Tests](#tests) | 15 tests, préparation des données et simulation de pannes | 6 | 25 |

### Comment lire les tableaux

- **Nouveau** désigne un fichier créé pour cette version (9 fichiers).
- **Complété** désigne un fichier qui existait déjà et qui était vide (22 fichiers).
- **Modifié** désigne un fichier dont le contenu a changé (23 fichiers).

Dans les tableaux, la mention **modifiée** distingue les fonctions qui existaient déjà. Toutes les autres ont été ajoutées. Les parenthèses `()` signalent une fonction. Le lien permet de consulter ses paramètres dans le code.

Dans `ZoneServiceImpl.create()`, `ZoneServiceImpl` est la classe et `create()` est la méthode. Python appelle `__init__()` à la création d’un objet pour initialiser ses données et ses dépendances.

## Comptes et chatbot

| Fichier | Fonction |
|---|---|
| [Sécurité](app/core/security.py) | Hachage bcrypt, création et vérification du JWT. |
| [Droits](app/core/dependencies.py) | Relit le compte en base, vérifie son rôle et compare la fiche au paramètre de l'URL. |
| [Comptes](app/modules/utilisateurs/service.py) | Gère la connexion, les associations aux fiches, les doublons et les règles de suppression. |
| [Schémas utilisateurs](app/modules/utilisateurs/shemas.py) | Vérifie la taille du mot de passe et la cohérence entre rôle et fiche. |
| [Premier gestionnaire](app/scripts/creer_gestionnaire.py) | Demande le mot de passe deux fois au terminal. |
| [Support](app/modules/chatbot/service.py) | Construit les messages à partir du prompt, du suivi public éventuel et de la question. |
| [Client Groq](app/modules/chatbot/client_ia.py) | Envoie les messages avec HTTPX et traduit les pannes en erreur `503`. |

## Comment le système traite une requête

Le livreur `7` vient de collecter le colis `42`. Il envoie la requête suivante.

```http
PATCH /livreurs/7/colis/42/statut
Authorization: Bearer <jeton-du-livreur-7>
Content-Type: application/json

{"statut": "COLLECTE", "commentaire": "Colis récupéré"}
```

1. **Réception de la demande.** La fonction `update_statut()` du routeur récupère `livreur_id` et `colis_id` dans l’URL. Le schéma `ColisStatutUpdate` valide le corps JSON.
2. **Préparation des dépendances.** FastAPI vérifie que le compte est celui du livreur `7` puis fournit `ColisServiceImpl` et les services dont il a besoin. Grâce à `Depends()`, ils partagent la même session SQLAlchemy pendant la requête.
3. **Vérification des règles métier.** Le service vérifie que le colis est affecté au livreur `7` et que son statut est `CREE`. Si le livreur ne correspond pas, l’API renvoie `403`. Si la transition est interdite, elle renvoie `409`.
4. **Enregistrement.** Le dépôt enregistre le nouveau statut avec SQLAlchemy. Dans la même transaction, `HistoriqueServiceImpl.create()` ajoute un événement avec le statut et le commentaire.
5. **Réponse et validation.** Le convertisseur transforme le colis en `ColisResponse`. Si le bloc `with self.repository.db.begin()` se termine sans erreur, SQLAlchemy valide la transaction avec `commit`. En cas d’erreur, `rollback` annule à la fois le changement de statut et l’ajout dans l’historique.

La méthode `flush()` envoie les changements à la base dans la transaction en cours. Elle permet notamment de récupérer un identifiant avant la validation finale par `commit()`. Avec `lock=True`, PostgreSQL fait patienter toute autre transaction qui veut modifier la même ligne jusqu’à la fin de la première.

Pour comprendre pourquoi un livreur ne peut pas recevoir un colis d’une autre zone, consultez `service_impl.py`. Pour connaître les données attendues, ouvrez `router.py` et `schemas.py`. Les requêtes vers la base de données se trouvent dans `repository.py`.

[Retour au sommaire](#sommaire)

## Configuration

Les fichiers à la racine du projet décrivent la configuration et les dépendances. Le point d’entrée `app/main.py` regroupe les routes des huit modules.

### [`.env.example`](.env.example) · Complété

Sert de modèle pour le fichier `.env` local. `APP_NAME` donne son nom à l’application, `DATABASE_URL` indique comment se connecter à la base et `UPLOAD_DIR` définit le dossier des preuves. `JWT_SECRET_KEY` est obligatoire et `JWT_EXPIRE_MINUTES` vaut 60 par défaut. `GROQ_API_KEY`, `GROQ_MODEL` et `GROQ_TIMEOUT_SECONDS` configurent le chatbot. Les identifiants réels restent dans `.env`.

### [`.gitignore`](.gitignore) · Modifié

Demande à Git d’ignorer les nouveaux fichiers des dossiers `.venv/`, `__pycache__/`, `.pytest_cache/` et `uploads/preuves/`, ainsi que les fichiers correspondant à `*.py[cod]`.

### [`requirements.txt`](requirements.txt) · Complété

Liste les bibliothèques à installer pour exécuter l’API et ses tests.

| Bibliothèques | Utilité |
|---|---|
| `fastapi`, `uvicorn` | Définir les routes et lancer le serveur. |
| `SQLAlchemy`, `psycopg`, `alembic` | Lire et écrire les données, se connecter à PostgreSQL et gérer les migrations. |
| `pydantic[email]`, `python-dotenv` | Valider les données et charger la configuration locale. |
| `python-multipart`, `pillow`, `pypdf` | Recevoir les fichiers et vérifier le contenu des images et des PDF. |
| `bcrypt`, `PyJWT`, `httpx` | Hacher les mots de passe, vérifier les jetons et appeler Groq. |
| `pytest`, `pytest-cov`, `httpx2` | Exécuter les tests et envoyer des requêtes HTTP à l’API de test. |

### [`README.md`](README.md) · Modifié

Présente l’installation, le démarrage, l’architecture et les routes. Les ajouts couvrent les filtres, un exemple de livraison complète dans Swagger et l’exécution des tests.

### [`app/main.py`](app/main.py) · Modifié

Enregistre les routeurs avec leurs contrôles d’accès avec `app.include_router()` et décrit les réponses d’erreur `422` et `500` dans Swagger. Les fonctions `home()` et `health()` existaient déjà.

[Retour au sommaire](#sommaire)

## Core

Ce module regroupe les outils partagés. Par exemple, pour renommer une zone, envoyez `{"nom": "Tanger centre"}` dans une requête `PATCH`. Le code postal reste inchangé. Un corps vide `{}` ou une valeur `null` dans un champ de modification partielle entraîne une réponse `422`.

### [`app/core/config.py`](app/core/config.py) · Modifié

Charge les variables du fichier `.env`. Par défaut, l’application s’appelle `SmartLogi` et conserve les preuves dans `uploads/preuves`. La constante `MAX_PROOF_SIZE` fixe la limite à 5 Mo, soit 5 242 880 octets.

### [`app/core/database.py`](app/core/database.py) · Modifié

Configure la connexion et les sessions SQLAlchemy. La fonction existante `get_db()` fournit une session et la ferme à la fin de la requête. La nouvelle fonction aide les services à reconnaître les doublons.

| Fonction ou méthode | Rôle |
|---|---|
| [`is_unique_violation()`](app/core/database.py#L15) | Renvoie `True` si une erreur `IntegrityError` signale une valeur déjà utilisée. Reconnaît le code `23505` de PostgreSQL et `SQLITE_CONSTRAINT_UNIQUE` de SQLite. Le service peut alors renvoyer `409` pour un code postal ou un e-mail en double. |

### [`app/core/pagination.py`](app/core/pagination.py) · Modifié

Ajoute le modèle `Page[T]` pour uniformiser les réponses paginées dans Swagger. `items` contient les résultats de la page, `total` le nombre de résultats, `page` le numéro de page, `size` sa capacité et `total_pages` le nombre de pages. `PaginationParams` et `paginate()` existaient déjà.

### [`app/core/schemas.py`](app/core/schemas.py) · Nouveau

`ErrorResponse` décrit les erreurs avec les champs `error.code` et `error.message`. `PartialUpdate` sert de base aux modifications partielles et refuse les champs inconnus.

| Fonction ou méthode | Rôle |
|---|---|
| [`PartialUpdate.check_fields()`](app/core/schemas.py#L13) | Examine uniquement les champs envoyés. Refuse un corps vide ou un champ contenant `null`, puis renvoie les données validées. |

[Retour au sommaire](#sommaire)

## Zones

Chaque zone possède un nom et un code postal unique de cinq chiffres. Une zone liée à un livreur ou à un colis ne peut pas être supprimée.

### [`app/modules/zones/router.py`](app/modules/zones/router.py) · Complété

Déclare les routes de gestion des zones sous `/zones` et transmet les demandes au service.

| Fonction | Route | Rôle |
|---|---|---|
| [`create_zone()`](app/modules/zones/router.py#L17) | `POST /zones` | Reçoit les données du modèle `ZoneCreate` et renvoie la nouvelle fiche avec le code `201`. |
| [`list_zones()`](app/modules/zones/router.py#L25) | `GET /zones` | Renvoie une page de zones selon `page` et `size`. |
| [`get_zone()`](app/modules/zones/router.py#L34) | `GET /zones/{zone_id}` | Demande au service de retrouver la zone avec l’identifiant `zone_id` fourni dans l’URL. |
| [`update_zone()`](app/modules/zones/router.py#L42) | `PATCH /zones/{zone_id}` | Reçoit les champs à corriger dans `ZoneUpdate` et renvoie la fiche mise à jour. |
| [`delete_zone()`](app/modules/zones/router.py#L51) | `DELETE /zones/{zone_id}` | Demande la suppression de la fiche. En cas de succès, renvoie `204` sans contenu. |

### [`app/modules/zones/dependencies.py`](app/modules/zones/dependencies.py) · Complété

Prépare les dépendances du routeur des zones à chaque requête grâce à `Depends()`.

| Fonction ou méthode | Rôle |
|---|---|
| [`get_zone_repository()`](app/modules/zones/dependencies.py#L13) | Crée `ZoneRepository` avec la session SQLAlchemy de la requête. |
| [`get_zone_service()`](app/modules/zones/dependencies.py#L17) | Construit `ZoneServiceImpl` avec le dépôt et les services qui vérifient les liens avec les colis et les livreurs. |

### [`app/modules/zones/service_impl.py`](app/modules/zones/service_impl.py) · Complété

`ZoneServiceImpl` applique les règles de gestion des zones. Chaque création, modification ou suppression s’exécute dans une transaction.

| Fonction ou méthode | Rôle |
|---|---|
| [`ZoneServiceImpl.__init__()`](app/modules/zones/service_impl.py#L19) | Conserve le dépôt et les services qui vérifient les liens avec les colis et les livreurs pour les opérations du service. |
| [`ZoneServiceImpl._get_zone()`](app/modules/zones/service_impl.py#L29) | Recherche la zone et lève `ZoneNotFoundException` avec le code `404` en cas d’absence. Peut verrouiller la ligne pour une écriture. |
| [`ZoneServiceImpl.find_by_id()`](app/modules/zones/service_impl.py#L35) | Convertit la fiche en `ZoneResponse` pour l’API. |
| [`ZoneServiceImpl.find_all()`](app/modules/zones/service_impl.py#L39) | Renvoie les zones triées par identifiant, avec le nombre total de zones. |
| [`ZoneServiceImpl._save()`](app/modules/zones/service_impl.py#L43) | Enregistre la fiche et la convertit en `ZoneResponse`. Traduit un doublon de code postal en erreur `409`. |
| [`ZoneServiceImpl.create()`](app/modules/zones/service_impl.py#L53) | Construit une zone à partir des données validées. La base garantit l’unicité du code postal. |
| [`ZoneServiceImpl.update()`](app/modules/zones/service_impl.py#L58) | Applique les changements et refuse un code postal déjà attribué à une autre zone. |
| [`ZoneServiceImpl.delete()`](app/modules/zones/service_impl.py#L64) | Supprime la zone si aucun livreur ni colis ne lui est rattaché. Sinon, renvoie `409`. |

### [`app/modules/zones/schemas.py`](app/modules/zones/schemas.py) · Modifié

`ZoneBase` contrôle les champs autorisés et refuse les champs inconnus. `ZoneUpdate` permet de modifier une partie de la fiche. Les champs disponibles sont le nom `nom` et le code postal `code_postal` de cinq chiffres.

### [`app/modules/zones/mapper.py`](app/modules/zones/mapper.py) · Modifié

Convertit les données entre les schémas Pydantic et le modèle SQLAlchemy. La modification concerne les mises à jour partielles.

| Fonction ou méthode | Rôle |
|---|---|
| [`ZoneMapper.update_model()`](app/modules/zones/mapper.py#L25) · modifiée | Utilise `model_dump(exclude_unset=True)` pour appliquer au modèle `Zone` les seuls champs reçus. Les autres valeurs restent intactes. |

### [`app/modules/zones/repository.py`](app/modules/zones/repository.py) · Modifié

Regroupe les requêtes sur les zones. Le service peut désormais demander un verrou avant une modification ou une suppression.

| Fonction ou méthode | Rôle |
|---|---|
| [`ZoneRepository.find_by_id()`](app/modules/zones/repository.py#L11) · modifiée | Recherche `Zone` par `zone_id` et renvoie `None` en cas d’absence. Avec `lock=True`, demande à PostgreSQL de verrouiller la ligne avec `FOR UPDATE` jusqu’à la fin de la transaction. |

### [`app/modules/zones/models.py`](app/modules/zones/models.py) · Modifié

Décrit la table `zones` et ses relations avec les livreurs et les colis. La seule modification supprime un import en double de `Base`. La structure de la table reste inchangée.

[Retour au sommaire](#sommaire)

## Livreurs

Chaque livreur appartient à une seule zone. Il peut en changer une fois tous ses colis livrés. Un colis qui lui reste associé empêche sa suppression, même après livraison.

### [`app/modules/livreurs/router.py`](app/modules/livreurs/router.py) · Complété

Déclare les routes de gestion des livreurs sous `/livreurs` et transmet les demandes au service.

| Fonction | Route | Rôle |
|---|---|---|
| [`create_livreur()`](app/modules/livreurs/router.py#L17) | `POST /livreurs` | Reçoit les données du modèle `LivreurCreate` et renvoie la nouvelle fiche avec le code `201`. |
| [`list_livreurs()`](app/modules/livreurs/router.py#L25) | `GET /livreurs` | Renvoie une page de livreurs selon `page` et `size`. Accepte aussi `id_zone` et `keyword`. |
| [`get_livreur()`](app/modules/livreurs/router.py#L36) | `GET /livreurs/{livreur_id}` | Demande au service de retrouver le livreur avec l’identifiant `livreur_id` fourni dans l’URL. |
| [`update_livreur()`](app/modules/livreurs/router.py#L44) | `PATCH /livreurs/{livreur_id}` | Reçoit les champs à corriger dans `LivreurUpdate` et renvoie la fiche mise à jour. |
| [`delete_livreur()`](app/modules/livreurs/router.py#L53) | `DELETE /livreurs/{livreur_id}` | Demande la suppression de la fiche. En cas de succès, renvoie `204` sans contenu. |

### [`app/modules/livreurs/dependencies.py`](app/modules/livreurs/dependencies.py) · Complété

Prépare les dépendances du routeur des livreurs à chaque requête grâce à `Depends()`.

| Fonction ou méthode | Rôle |
|---|---|
| [`get_livreur_service()`](app/modules/livreurs/dependencies.py#L12) | Construit `LivreurServiceImpl` avec le dépôt et le service des zones et celui qui vérifie les liens avec les colis. |

### [`app/modules/livreurs/service.py`](app/modules/livreurs/service.py) · Modifié

Le contrat abstrait `LivreurService` précise les opérations proposées par le service. La recherche accepte désormais une demande de verrouillage lors de l’affectation.

| Fonction ou méthode | Rôle |
|---|---|
| [`LivreurService.find_by_id()`](app/modules/livreurs/service.py#L13) · modifiée | Déclare la recherche par identifiant avec le paramètre facultatif `lock=False`. `LivreurServiceImpl` fournit l’implémentation. |

### [`app/modules/livreurs/references.py`](app/modules/livreurs/references.py) · Nouveau

Permet au service des zones de vérifier si un livreur dépend d’une zone sans charger tout le service de gestion des livreurs.

| Fonction ou méthode | Rôle |
|---|---|
| [`LivreurReferenceServiceImpl.__init__()`](app/modules/livreurs/references.py#L12) | Conserve `LivreurRepository` pour les vérifications. |
| [`LivreurReferenceServiceImpl.exists_by_zone()`](app/modules/livreurs/references.py#L15) | Renvoie `True` si au moins un livreur appartient à la zone `zone_id`. Cette information permet de bloquer sa suppression. |
| [`get_livreur_repository()`](app/modules/livreurs/references.py#L19) | Crée `LivreurRepository` avec la session SQLAlchemy de la requête. |
| [`get_livreur_reference_service()`](app/modules/livreurs/references.py#L23) | Crée `LivreurReferenceServiceImpl` pour les services qui ont seulement besoin de vérifier les liens avec les livreurs. |

### [`app/modules/livreurs/service_impl.py`](app/modules/livreurs/service_impl.py) · Complété

`LivreurServiceImpl` applique les règles de gestion des livreurs. Chaque création, modification ou suppression s’exécute dans une transaction.

| Fonction ou méthode | Rôle |
|---|---|
| [`LivreurServiceImpl.__init__()`](app/modules/livreurs/service_impl.py#L16) | Conserve le dépôt et le service des zones et celui qui vérifie les liens avec les colis pour les opérations du service. |
| [`LivreurServiceImpl._get_livreur()`](app/modules/livreurs/service_impl.py#L26) | Recherche le livreur et lève `LivreurNotFoundException` avec le code `404` en cas d’absence. Peut verrouiller la ligne pour une écriture. |
| [`LivreurServiceImpl.find_by_id()`](app/modules/livreurs/service_impl.py#L32) | Convertit la fiche en `LivreurResponse` pour l’API. Pendant une affectation, `lock=True` empêche un changement simultané de zone. |
| [`LivreurServiceImpl.find_all()`](app/modules/livreurs/service_impl.py#L36) | Filtre par `id_zone` et recherche `keyword` dans le nom, le prénom, le téléphone ou le véhicule. Renvoie la page et le total. |
| [`LivreurServiceImpl._save()`](app/modules/livreurs/service_impl.py#L46) | Enregistre la fiche et la convertit en `LivreurResponse`. |
| [`LivreurServiceImpl.create()`](app/modules/livreurs/service_impl.py#L50) | Vérifie que la zone existe avant de créer le livreur et de l’y rattacher. |
| [`LivreurServiceImpl.update()`](app/modules/livreurs/service_impl.py#L56) | Vérifie la nouvelle zone et refuse le changement avec `409` si un colis reste à livrer. Les autres informations, comme le véhicule, restent modifiables. |
| [`LivreurServiceImpl.delete()`](app/modules/livreurs/service_impl.py#L69) | Supprime le livreur si aucun colis ne lui est associé. Même un colis livré entraîne un refus avec `409` s’il lui reste rattaché. |

### [`app/modules/livreurs/schemas.py`](app/modules/livreurs/schemas.py) · Modifié

`LivreurBase` contrôle les champs autorisés et refuse les champs inconnus. `LivreurUpdate` permet de modifier une partie de la fiche. Les champs disponibles sont le nom `nom`, le prénom `prenom`, le téléphone `telephone`, le véhicule `vehicule` et la zone `id_zone`.

### [`app/modules/livreurs/mapper.py`](app/modules/livreurs/mapper.py) · Modifié

Convertit les données entre les schémas Pydantic et le modèle SQLAlchemy. La modification concerne les mises à jour partielles.

| Fonction ou méthode | Rôle |
|---|---|
| [`LivreurMapper.update_model()`](app/modules/livreurs/mapper.py#L29) · modifiée | Utilise `model_dump(exclude_unset=True)` pour appliquer au modèle `Livreur` les seuls champs reçus. Les autres valeurs restent intactes. |

### [`app/modules/livreurs/repository.py`](app/modules/livreurs/repository.py) · Modifié

Regroupe les requêtes sur les livreurs. Le service peut désormais demander un verrou avant une modification ou une suppression.

| Fonction ou méthode | Rôle |
|---|---|
| [`LivreurRepository.find_by_id()`](app/modules/livreurs/repository.py#L12) · modifiée | Recherche `Livreur` par `livreur_id` et renvoie `None` en cas d’absence. Avec `lock=True`, demande à PostgreSQL de verrouiller la ligne avec `FOR UPDATE` jusqu’à la fin de la transaction. |

[Retour au sommaire](#sommaire)

## Clients

Le dossier `expediteurs` correspond aux routes `/clients`. Le client est la personne qui envoie un colis. Les fonctions qui créent ses colis et affichent leur liste figurent dans la section [Colis](#colis).

### [`app/modules/expediteurs/router.py`](app/modules/expediteurs/router.py) · Complété

Déclare les routes de gestion des clients expéditeurs sous `/clients` et transmet les demandes au service.

| Fonction | Route | Rôle |
|---|---|---|
| [`create_client()`](app/modules/expediteurs/router.py#L17) | `POST /clients` | Reçoit les données du modèle `ClientExpediteurCreate` et renvoie la nouvelle fiche avec le code `201`. |
| [`list_clients()`](app/modules/expediteurs/router.py#L25) | `GET /clients` | Renvoie une page de clients expéditeurs selon `page` et `size`. Accepte aussi `keyword` pour la recherche. |
| [`get_client()`](app/modules/expediteurs/router.py#L35) | `GET /clients/{client_id}` | Demande au service de retrouver le client avec l’identifiant `client_id` fourni dans l’URL. |
| [`update_client()`](app/modules/expediteurs/router.py#L43) | `PATCH /clients/{client_id}` | Reçoit les champs à corriger dans `ClientExpediteurUpdate` et renvoie la fiche mise à jour. |
| [`delete_client()`](app/modules/expediteurs/router.py#L52) | `DELETE /clients/{client_id}` | Demande la suppression de la fiche. En cas de succès, renvoie `204` sans contenu. |

### [`app/modules/expediteurs/dependencies.py`](app/modules/expediteurs/dependencies.py) · Complété

Prépare les dépendances du routeur des clients expéditeurs à chaque requête grâce à `Depends()`.

| Fonction ou méthode | Rôle |
|---|---|
| [`get_client_repository()`](app/modules/expediteurs/dependencies.py#L11) | Crée `ClientExpediteurRepository` avec la session SQLAlchemy de la requête. |
| [`get_client_service()`](app/modules/expediteurs/dependencies.py#L15) | Construit `ClientExpediteurServiceImpl` avec le dépôt et le service qui vérifie les liens avec les colis de l’expéditeur. |

### [`app/modules/expediteurs/service_impl.py`](app/modules/expediteurs/service_impl.py) · Complété

`ClientExpediteurServiceImpl` applique les règles de gestion des clients expéditeurs. Chaque création, modification ou suppression s’exécute dans une transaction.

| Fonction ou méthode | Rôle |
|---|---|
| [`ClientExpediteurServiceImpl.__init__()`](app/modules/expediteurs/service_impl.py#L18) | Conserve le dépôt et le service qui vérifie les liens avec les colis de l’expéditeur pour les opérations du service. |
| [`ClientExpediteurServiceImpl._get_client()`](app/modules/expediteurs/service_impl.py#L26) | Recherche le client et lève `ClientExpediteurNotFoundException` avec le code `404` en cas d’absence. Peut verrouiller la ligne pour une écriture. |
| [`ClientExpediteurServiceImpl.find_by_id()`](app/modules/expediteurs/service_impl.py#L32) | Convertit la fiche en `ClientExpediteurResponse` pour l’API. |
| [`ClientExpediteurServiceImpl.find_all()`](app/modules/expediteurs/service_impl.py#L36) | Recherche `keyword` dans le nom, le prénom, l’e-mail ou le téléphone avant la pagination. Renvoie la page et le total. |
| [`ClientExpediteurServiceImpl._save()`](app/modules/expediteurs/service_impl.py#L45) | Enregistre la fiche et la convertit en `ClientExpediteurResponse`. Traduit un doublon d’adresse e-mail en erreur `409`. |
| [`ClientExpediteurServiceImpl.create()`](app/modules/expediteurs/service_impl.py#L55) | Crée un `ClientExpediteur` avec une adresse e-mail unique. |
| [`ClientExpediteurServiceImpl.update()`](app/modules/expediteurs/service_impl.py#L60) | Modifie les champs reçus et refuse une adresse e-mail déjà utilisée par un autre expéditeur. |
| [`ClientExpediteurServiceImpl.delete()`](app/modules/expediteurs/service_impl.py#L66) | Supprime le client si aucun colis enregistré ne lui est associé. Sinon, renvoie `409`. |

### [`app/modules/expediteurs/schemas.py`](app/modules/expediteurs/schemas.py) · Modifié

`ClientExpediteurBase` contrôle les champs autorisés et refuse les champs inconnus. `ClientExpediteurUpdate` permet de modifier une partie de la fiche. Les champs disponibles sont le nom `nom`, le prénom `prenom`, l’adresse e-mail `email`, le téléphone `telephone` et l’adresse postale `adresse`.

### [`app/modules/expediteurs/mapper.py`](app/modules/expediteurs/mapper.py) · Modifié

Convertit les données entre les schémas Pydantic et le modèle SQLAlchemy. La modification concerne les mises à jour partielles.

| Fonction ou méthode | Rôle |
|---|---|
| [`ClientExpediteurMapper.update_model()`](app/modules/expediteurs/mapper.py#L29) · modifiée | Utilise `model_dump(exclude_unset=True)` pour appliquer au modèle `ClientExpediteur` les seuls champs reçus. Les autres valeurs restent intactes. |

### [`app/modules/expediteurs/repository.py`](app/modules/expediteurs/repository.py) · Modifié

Regroupe les requêtes sur les clients expéditeurs. Le service peut désormais demander un verrou avant une modification ou une suppression.

| Fonction ou méthode | Rôle |
|---|---|
| [`ClientExpediteurRepository.find_by_id()`](app/modules/expediteurs/repository.py#L12) · modifiée | Recherche `ClientExpediteur` par `client_id` et renvoie `None` en cas d’absence. Avec `lock=True`, demande à PostgreSQL de verrouiller la ligne avec `FOR UPDATE` jusqu’à la fin de la transaction. |

[Retour au sommaire](#sommaire)

## Destinataires

Le destinataire est la personne qui reçoit le colis. Plusieurs destinataires peuvent partager la même adresse e-mail. La fonction `track_colis()` de la section [Colis](#colis) permet de suivre une livraison par son numéro.

### [`app/modules/destinataires/router.py`](app/modules/destinataires/router.py) · Complété

Déclare les routes de gestion des destinataires sous `/destinataires` et transmet les demandes au service.

| Fonction | Route | Rôle |
|---|---|---|
| [`create_destinataire()`](app/modules/destinataires/router.py#L17) | `POST /destinataires` | Reçoit les données du modèle `DestinataireCreate` et renvoie la nouvelle fiche avec le code `201`. |
| [`list_destinataires()`](app/modules/destinataires/router.py#L25) | `GET /destinataires` | Renvoie une page de destinataires selon `page` et `size`. |
| [`get_destinataire()`](app/modules/destinataires/router.py#L34) | `GET /destinataires/{destinataire_id}` | Demande au service de retrouver le destinataire avec l’identifiant `destinataire_id` fourni dans l’URL. |
| [`update_destinataire()`](app/modules/destinataires/router.py#L42) | `PATCH /destinataires/{destinataire_id}` | Reçoit les champs à corriger dans `DestinataireUpdate` et renvoie la fiche mise à jour. |
| [`delete_destinataire()`](app/modules/destinataires/router.py#L51) | `DELETE /destinataires/{destinataire_id}` | Demande la suppression de la fiche. En cas de succès, renvoie `204` sans contenu. |

### [`app/modules/destinataires/dependencies.py`](app/modules/destinataires/dependencies.py) · Complété

Prépare les dépendances du routeur des destinataires à chaque requête grâce à `Depends()`.

| Fonction ou méthode | Rôle |
|---|---|
| [`get_destinataire_repository()`](app/modules/destinataires/dependencies.py#L11) | Crée `DestinataireRepository` avec la session SQLAlchemy de la requête. |
| [`get_destinataire_service()`](app/modules/destinataires/dependencies.py#L15) | Construit `DestinataireServiceImpl` avec le dépôt et le service qui vérifie les liens avec les colis destinés à cette personne. |

### [`app/modules/destinataires/service_impl.py`](app/modules/destinataires/service_impl.py) · Complété

`DestinataireServiceImpl` applique les règles de gestion des destinataires. Chaque création, modification ou suppression s’exécute dans une transaction.

| Fonction ou méthode | Rôle |
|---|---|
| [`DestinataireServiceImpl.__init__()`](app/modules/destinataires/service_impl.py#L14) | Conserve le dépôt et le service qui vérifie les liens avec les colis destinés à cette personne pour les opérations du service. |
| [`DestinataireServiceImpl._get_destinataire()`](app/modules/destinataires/service_impl.py#L22) | Recherche le destinataire et lève `DestinataireNotFoundException` avec le code `404` en cas d’absence. Peut verrouiller la ligne pour une écriture. |
| [`DestinataireServiceImpl.find_by_id()`](app/modules/destinataires/service_impl.py#L28) | Convertit la fiche en `DestinataireResponse` pour l’API. |
| [`DestinataireServiceImpl.find_all()`](app/modules/destinataires/service_impl.py#L32) | Renvoie une page de destinataires triés par identifiant et le nombre total de destinataires. |
| [`DestinataireServiceImpl._save()`](app/modules/destinataires/service_impl.py#L36) | Enregistre la fiche et la convertit en `DestinataireResponse`. |
| [`DestinataireServiceImpl.create()`](app/modules/destinataires/service_impl.py#L40) | Crée un `Destinataire`. Une adresse e-mail déjà utilisée par un autre destinataire est acceptée. |
| [`DestinataireServiceImpl.update()`](app/modules/destinataires/service_impl.py#L45) | Corrige les seules données envoyées. On peut ainsi modifier `adresse` en conservant le téléphone et l’e-mail. |
| [`DestinataireServiceImpl.delete()`](app/modules/destinataires/service_impl.py#L51) | Supprime le destinataire si aucun colis ne lui est destiné. Sinon, renvoie `409`. |

### [`app/modules/destinataires/schemas.py`](app/modules/destinataires/schemas.py) · Modifié

`DestinataireBase` contrôle les champs autorisés et refuse les champs inconnus. `DestinataireUpdate` permet de modifier une partie de la fiche. Les champs disponibles sont le nom `nom`, le prénom `prenom`, l’adresse e-mail `email`, le téléphone `telephone` et l’adresse postale `adresse`.

### [`app/modules/destinataires/mapper.py`](app/modules/destinataires/mapper.py) · Modifié

Convertit les données entre les schémas Pydantic et le modèle SQLAlchemy. La modification concerne les mises à jour partielles.

| Fonction ou méthode | Rôle |
|---|---|
| [`DestinataireMapper.update_model()`](app/modules/destinataires/mapper.py#L29) · modifiée | Utilise `model_dump(exclude_unset=True)` pour appliquer au modèle `Destinataire` les seuls champs reçus. Les autres valeurs restent intactes. |

### [`app/modules/destinataires/repository.py`](app/modules/destinataires/repository.py) · Modifié

Regroupe les requêtes sur les destinataires. Le service peut désormais demander un verrou avant une modification ou une suppression.

| Fonction ou méthode | Rôle |
|---|---|
| [`DestinataireRepository.find_by_id()`](app/modules/destinataires/repository.py#L11) · modifiée | Recherche `Destinataire` par `destinataire_id` et renvoie `None` en cas d’absence. Avec `lock=True`, demande à PostgreSQL de verrouiller la ligne avec `FOR UPDATE` jusqu’à la fin de la transaction. |

[Retour au sommaire](#sommaire)

## Colis

Le colis passe par les cinq statuts suivants, dans cet ordre et sans saut d’étape.

```text
CREE → COLLECTE → EN_STOCK → EN_TRANSIT → LIVRE
```

| Opération | Conditions |
|---|---|
| Corriger ou supprimer un colis | Uniquement au statut `CREE`. Un changement de zone annule l’affectation en cours et ajoute un événement à l’historique. |
| Affecter ou réaffecter un livreur | Aux statuts `CREE`, `COLLECTE` et `EN_STOCK`. Le livreur doit appartenir à la zone du colis. |
| Modifier la priorité | À tout moment avant `LIVRE`, via la route dédiée. |
| Déposer ou remplacer une preuve | Uniquement au statut `EN_TRANSIT`, par le livreur affecté. |
| Confirmer la livraison | Pour passer de `EN_TRANSIT` à `LIVRE`, le chemin de la preuve doit être enregistré et le fichier doit exister. |

L’API vérifie l’identité et la fiche de l’acteur connecté avant les opérations de livraison. La modification générale du colis interdit de changer le numéro de suivi, le client, la date de création et le statut.

### [`app/modules/colis/router.py`](app/modules/colis/router.py) · Complété

Déclare 12 opérations sous `/colis`, `/clients`, `/livreurs` et `/suivi` selon la ressource et l’acteur concernés.

| Fonction | Route | Rôle |
|---|---|---|
| [`create_colis()`](app/modules/colis/router.py#L25) | `POST /clients/{client_id}/colis` | Lit `client_id` dans l’URL et les données de `ColisCreate` dans le corps JSON. Renvoie le colis et son numéro de suivi avec le code `201`. |
| [`list_colis()`](app/modules/colis/router.py#L35) | `GET /colis` | Transmet les filtres, la recherche et le tri au service, puis renvoie une page de colis. Le paramètre `ville` correspond à `ville_destination`. `order=desc` demande un tri décroissant. |
| [`list_client_colis()`](app/modules/colis/router.py#L64) | `GET /clients/{client_id}/colis` | Affiche les colis d’un expéditeur. `en_cours=true` sélectionne les colis à livrer et `false` les colis livrés. Accepte aussi `statut` et `priorite`. |
| [`list_livreur_colis()`](app/modules/colis/router.py#L80) | `GET /livreurs/{livreur_id}/colis` | Affiche les colis affectés au livreur avec des filtres par statut, priorité, zone et ville. |
| [`get_colis()`](app/modules/colis/router.py#L96) | `GET /colis/{colis_id}` | Renvoie les détails du colis à partir de son identifiant interne `colis_id`. |
| [`update_colis()`](app/modules/colis/router.py#L101) | `PATCH /colis/{colis_id}` | Reçoit les corrections autorisées par `ColisUpdate` et demande au service de les appliquer. |
| [`delete_colis()`](app/modules/colis/router.py#L110) | `DELETE /colis/{colis_id}` | Demande la suppression du colis et de son historique. Renvoie `204` en cas de succès. |
| [`assign_livreur()`](app/modules/colis/router.py#L115) | `PUT /colis/{colis_id}/affectation` | Lit `id_livreur` dans le corps JSON pour affecter un livreur ou remplacer le livreur actuel. |
| [`update_priorite()`](app/modules/colis/router.py#L124) | `PATCH /colis/{colis_id}/priorite` | Transmet au service la nouvelle valeur du champ `priorite`. |
| [`update_statut()`](app/modules/colis/router.py#L133) | `PATCH /livreurs/{livreur_id}/colis/{colis_id}/statut` | Lit les identifiants du livreur et du colis dans l’URL, puis le statut demandé et le commentaire facultatif dans le corps de la requête. |
| [`upload_proof()`](app/modules/colis/router.py#L143) | `PUT /livreurs/{livreur_id}/colis/{colis_id}/preuve` | Lit le champ `file` du formulaire `multipart/form-data` jusqu’à la taille maximale plus un octet pour détecter un dépassement. Transmet le nom, le type et le contenu au service. |
| [`track_colis()`](app/modules/colis/router.py#L158) | `GET /suivi/{numero_suivi}` | Recherche le numéro de suivi et renvoie `SuiviResponse` avec les étapes datées sans commentaires. La réponse exclut les coordonnées du client et le chemin de la preuve. |

### [`app/modules/colis/dependencies.py`](app/modules/colis/dependencies.py) · Complété

Réunit les services du module dans une même session SQLAlchemy pour chaque requête.

| Fonction ou méthode | Rôle |
|---|---|
| [`get_colis_service()`](app/modules/colis/dependencies.py#L18) | Construit `ColisServiceImpl` avec `ColisRepository` et les services des expéditeurs, des destinataires, des zones, des livreurs et de l’historique. Le partage de la session permet d’enregistrer le colis et son historique dans une seule transaction. |

### [`app/modules/colis/service_impl.py`](app/modules/colis/service_impl.py) · Complété

`ColisServiceImpl` applique les règles métier. Le dictionnaire `NEXT_STATUS` indique l’unique étape suivante autorisée pour chaque statut avant la livraison. Les méthodes qui commencent par un seul `_` servent aux vérifications internes.

| Fonction ou méthode | Rôle |
|---|---|
| [`ColisServiceImpl.__init__()`](app/modules/colis/service_impl.py#L46) | Conserve le dépôt des colis et les cinq services nécessaires au module. |
| [`ColisServiceImpl._get_colis()`](app/modules/colis/service_impl.py#L62) | Recherche le colis par identifiant. Lève `ColisNotFoundException` avec le code `404` en cas d’absence. Peut verrouiller la ligne avant une modification. |
| [`ColisServiceImpl._get_assigned_colis()`](app/modules/colis/service_impl.py#L69) | Verrouille le colis et compare son `id_livreur` au livreur de l’URL. Refuse l’opération avec `403` si le colis est sans livreur ou affecté à une autre personne. |
| [`ColisServiceImpl.find_by_id()`](app/modules/colis/service_impl.py#L75) | Récupère un colis et le convertit en `ColisResponse`. |
| [`ColisServiceImpl.find_all()`](app/modules/colis/service_impl.py#L78) | Combine les filtres `statut`, `priorite`, `id_zone`, `id_livreur`, `id_client_expediteur`, `ville_destination` et `en_cours` avec la recherche et le tri. Renvoie la page demandée et le nombre total de résultats après filtrage. |
| [`ColisServiceImpl.find_by_client()`](app/modules/colis/service_impl.py#L102) | Vérifie que l’expéditeur existe, puis appelle `find_all()` avec son `id_client_expediteur` pour limiter la liste à ses colis. |
| [`ColisServiceImpl.find_by_livreur()`](app/modules/colis/service_impl.py#L117) | Vérifie que le livreur existe et limite les résultats de `find_all()` aux colis qui lui sont affectés. |
| [`ColisServiceImpl.suivre()`](app/modules/colis/service_impl.py#L133) | Recherche le colis par `numero_suivi` et récupère ses événements. Un numéro inconnu entraîne une réponse `404`. |
| [`ColisServiceImpl.create()`](app/modules/colis/service_impl.py#L141) | Vérifie l’existence de l’expéditeur, du destinataire et de la zone. Utilise un numéro temporaire pour obtenir l’identifiant du colis, puis forme le numéro définitif avec l’année et l’identifiant, par exemple `SL-2026-000123`. Crée le colis sans livreur et enregistre le premier événement `CREE` dans la même transaction. |
| [`ColisServiceImpl.update()`](app/modules/colis/service_impl.py#L156) | Autorise les corrections au statut `CREE` uniquement. Vérifie le destinataire et la zone fournis. Si la zone change, annule l’affectation éventuelle et inscrit l’identifiant de l’ancien livreur dans l’historique. |
| [`ColisServiceImpl.delete()`](app/modules/colis/service_impl.py#L177) | Refuse la suppression après la collecte avec `409`. Au statut `CREE`, supprime le colis. La base efface les événements associés grâce à `ON DELETE CASCADE`. |
| [`ColisServiceImpl.assign_livreur()`](app/modules/colis/service_impl.py#L185) | Contrôle le statut du colis et la zone du livreur. Une autre zone entraîne un refus avec `422`. Enregistre les identifiants des livreurs concernés dans le commentaire. Répéter la même affectation ne crée aucun événement supplémentaire. |
| [`ColisServiceImpl.update_statut()`](app/modules/colis/service_impl.py#L208) | Vérifie le livreur et la transition selon `NEXT_STATUS`. Un saut ou un retour en arrière entraîne une réponse `409`. Avant `LIVRE`, exige un chemin enregistré et un fichier présent, sinon renvoie `422`. Enregistre le statut et le commentaire dans la même transaction. |
| [`ColisServiceImpl.update_priorite()`](app/modules/colis/service_impl.py#L225) | Modifie uniquement `priorite` avec la valeur `BASSE`, `NORMALE` ou `HAUTE`. Refuse le changement avec `409` après la livraison. |
| [`ColisServiceImpl.upload_proof()`](app/modules/colis/service_impl.py#L236) | Vérifie le livreur et le statut `EN_TRANSIT`, valide le fichier et le stocke sous un nom aléatoire. Supprime l’ancienne preuve après validation de la transaction. En cas d’échec, tente de retirer le nouveau fichier et conserve l’ancienne preuve. |

### [`app/modules/colis/schemas.py`](app/modules/colis/schemas.py) · Modifié

Définit les données acceptées et les réponses de l’API. `ColisBase` refuse les champs inconnus et exige un poids strictement positif, exprimé en kilogrammes avec deux décimales au maximum.

| Schéma | Rôle |
|---|---|
| `ColisCreate` | Décrit les données de création. La priorité par défaut est `NORMALE`. L’identifiant de l’expéditeur vient de l’URL. |
| `ColisUpdate` | Autorise la correction d’un ou plusieurs champs parmi `description`, `poids`, `ville_destination`, `id_destinataire` et `id_zone`. |
| `ColisAffectation` | Exige un `id_livreur` positif. |
| `ColisStatutUpdate` | Exige un `statut` et accepte un `commentaire` facultatif de 500 caractères au maximum. |
| `ColisPrioriteUpdate` | Accepte uniquement `priorite` sur la route dédiée. |
| `ColisResponse` | Décrit la réponse détaillée avec les identifiants, la date de création et le chemin de la preuve. |
| `SuiviResponse` | Limite la réponse de suivi à `numero_suivi`, `statut`, `priorite`, `ville_destination`, `date_creation` et `etapes`. |

| Fonction ou méthode | Rôle |
|---|---|
| [`ColisResponse.format_poids()`](app/modules/colis/schemas.py#L77) | Affiche toujours le poids avec deux décimales dans le JSON. Par exemple, un poids de 3 kg devient `"3.00"`. |

### [`app/modules/colis/mapper.py`](app/modules/colis/mapper.py) · Modifié

Convertit les données entre les schémas Pydantic et le modèle SQLAlchemy `Colis`.

| Fonction ou méthode | Rôle |
|---|---|
| [`ColisMapper.to_model()`](app/modules/colis/mapper.py#L13) · modifiée | Construit le colis à partir du schéma reçu, de l’identifiant du client issu de l’URL et du numéro fourni par le service. |
| [`ColisMapper.update_model()`](app/modules/colis/mapper.py#L36) · modifiée | Applique uniquement les corrections envoyées et conserve les autres données du colis. |

### [`app/modules/colis/repository.py`](app/modules/colis/repository.py) · Modifié

Regroupe les requêtes sur les colis. La méthode existante `find_all()` recherche `keyword` dans le numéro de suivi, la description et la ville. Le paramètre `sort_by` accepte `id`, `date_creation`, `ville_destination`, `id_zone`, `id_livreur`, `priorite` et `statut`. La modification concerne la lecture d’un seul colis.

| Fonction ou méthode | Rôle |
|---|---|
| [`ColisRepository.find_by_id()`](app/modules/colis/repository.py#L13) · modifiée | Recherche `Colis` par identifiant et renvoie `None` en cas d’absence. Avec `lock=True`, verrouille la ligne dans PostgreSQL pour empêcher deux modifications simultanées du même colis. |

### [`app/modules/colis/references.py`](app/modules/colis/references.py) · Nouveau

Fournit des vérifications simples aux autres modules. Les méthodes de contrôle renvoient `True` ou `False` sans avoir à construire le service complet des colis.

| Fonction ou méthode | Rôle |
|---|---|
| [`ColisReferenceServiceImpl.__init__()`](app/modules/colis/references.py#L12) | Conserve `ColisRepository` pour les requêtes de vérification. |
| [`ColisReferenceServiceImpl.exists_by_id()`](app/modules/colis/references.py#L15) | Vérifie que le colis existe avant de consulter son historique. |
| [`ColisReferenceServiceImpl.exists_by_zone()`](app/modules/colis/references.py#L18) | Vérifie si un colis est lié à une zone avant sa suppression. |
| [`ColisReferenceServiceImpl.exists_by_livreur()`](app/modules/colis/references.py#L21) | Indique si un colis est affecté au livreur, même après livraison. Ce contrôle protège la fiche du livreur contre la suppression. |
| [`ColisReferenceServiceImpl.exists_by_client()`](app/modules/colis/references.py#L24) | Vérifie si un colis de l’expéditeur est encore enregistré avant de supprimer sa fiche. |
| [`ColisReferenceServiceImpl.exists_by_destinataire()`](app/modules/colis/references.py#L27) | Vérifie si un colis est lié au destinataire avant de supprimer sa fiche. |
| [`ColisReferenceServiceImpl.exists_non_livre_by_livreur()`](app/modules/colis/references.py#L30) | Indique si le livreur a encore au moins un colis dont le statut diffère de `LIVRE`. Ce contrôle détermine s’il peut changer de zone. |
| [`get_colis_repository()`](app/modules/colis/references.py#L34) | Construit `ColisRepository` avec la session de la requête. |
| [`get_colis_reference_service()`](app/modules/colis/references.py#L38) | Fournit `ColisReferenceServiceImpl` aux autres services à partir du même dépôt. |

### [`app/modules/colis/proof.py`](app/modules/colis/proof.py) · Nouveau

Regroupe la validation et la suppression des fichiers de preuve. Le dictionnaire `FORMATS` associe les extensions `.jpg`, `.jpeg`, `.png` et `.pdf` aux types de fichiers attendus.

| Fonction ou méthode | Rôle |
|---|---|
| [`validate_proof()`](app/modules/colis/proof.py#L24) | Vérifie que le fichier contient des données, respecte la limite de 5 Mo et correspond à son extension et à son `Content-Type`. Utilise Pillow pour les images et pypdf pour les PDF. Renvoie l’extension acceptée ou une erreur `422`. |
| [`remove_proof()`](app/modules/colis/proof.py#L49) | Tente de supprimer un fichier situé directement dans `UPLOAD_DIR`. Ignore un fichier déjà absent et consigne les erreurs de suppression dans les journaux. |

[Retour au sommaire](#sommaire)

## Historique

Le système conserve les événements de création, d’affectation, de réaffectation, d’annulation d’affectation et de changement de statut. L’API permet de consulter le journal. Seul le service interne ajoute des événements. La suppression autorisée d’un colis entraîne celle de son historique.

### [`app/modules/historique/router.py`](app/modules/historique/router.py) · Complété

Expose une route de lecture de l’historique complet à partir de l’identifiant interne du colis.

| Fonction | Route | Rôle |
|---|---|---|
| [`get_historique()`](app/modules/historique/router.py#L12) | `GET /colis/{colis_id}/historique` | Transmet `colis_id` au service et renvoie tous les événements sous forme de `HistoriqueResponse`, sans pagination. |

### [`app/modules/historique/dependencies.py`](app/modules/historique/dependencies.py) · Complété

Prépare le service d’historique avec la même session que celle du colis.

| Fonction ou méthode | Rôle |
|---|---|
| [`get_historique_repository()`](app/modules/historique/dependencies.py#L11) | Construit `HistoriqueRepository` à partir de `db`. |
| [`get_historique_service()`](app/modules/historique/dependencies.py#L15) | Fournit à `HistoriqueServiceImpl` le dépôt de l’historique et le service de vérification des colis. |

### [`app/modules/historique/service_impl.py`](app/modules/historique/service_impl.py) · Complété

`HistoriqueServiceImpl` enregistre les événements demandés par le service des colis et les restitue dans l’ordre chronologique.

| Fonction ou méthode | Rôle |
|---|---|
| [`HistoriqueServiceImpl.__init__()`](app/modules/historique/service_impl.py#L11) | Conserve `HistoriqueRepository` et `ColisReferenceService`. |
| [`HistoriqueServiceImpl.find_by_colis()`](app/modules/historique/service_impl.py#L19) | Vérifie que le colis existe et renvoie les événements du plus ancien au plus récent. À date et heure égales, les identifiants déterminent l’ordre. |
| [`HistoriqueServiceImpl.create()`](app/modules/historique/service_impl.py#L27) | Construit un événement avec `id_colis`, le statut et le commentaire facultatif. Le dépôt effectue un `flush`. Le service des colis valide ensuite l’ensemble de la transaction pour pouvoir tout annuler en cas d’échec. |

### [`app/modules/historique/exceptions.py`](app/modules/historique/exceptions.py) · Complété

Définit l’erreur de consultation de l’historique d’un colis inexistant.

| Fonction ou méthode | Rôle |
|---|---|
| [`HistoriqueNotFoundException.__init__()`](app/modules/historique/exceptions.py#L6) | Transmet le message et le code `404` à `SDMSException` pour conserver le format commun des erreurs. |

[Retour au sommaire](#sommaire)

## Tests

Les tests unitaires fonctionnent sans base. Les tests d'intégration utilisent exclusivement PostgreSQL sur `smartlogi_test`. Voir la [configuration des tests](README.md#tests).

### [`tests/conftest.py`](tests/conftest.py)

| Fonction ou classe | Rôle |
|---|---|
| `base_test()` | Vérifie le nom de la base avant de lancer les migrations Alembic. |
| `connection()` | Vide les tables de test et réinitialise les identifiants. |
| `FauxClientIA` | Mémorise les messages et renvoie un texte fixe ou simule une panne. |
| `client()` | Crée le client HTTP sans jeton, remplace le modèle et isole les preuves. |
| `creer_compte()` et `connecter()` | Créent les utilisateurs de test et récupèrent les en-têtes d'authentification. |
| `api()` | Fournit un client HTTP authentifié comme gestionnaire. |
| `references()` | Crée deux zones, un expéditeur, un destinataire et trois livreurs. |
| `colis()` et `en_transit()` | Créent un colis et préparent une livraison en transit. |

Les [tests d'accès](tests/integration/test_auth.py) et de [gestion des comptes](tests/integration/test_utilisateurs.py) vérifient les rôles et les protections. Le [test du chatbot](tests/integration/test_chatbot_api.py) vérifie les messages transmis au faux modèle. Les [tests de l'adaptateur Groq](tests/unit/test_chatbot.py) simulent les réponses HTTP.

### [`tests/integration/test_references.py`](tests/integration/test_references.py) · Nouveau

Vérifie la gestion des zones, des livreurs, des expéditeurs et des destinataires via l’API.

| Fonction ou méthode | Rôle |
|---|---|
| [`test_crud_zone()`](tests/integration/test_references.py#L1) | Teste la création, la lecture, le changement du nom seul, la consultation de la liste et la suppression. Vérifie le refus des codes postaux invalides ou déjà utilisés. |
| [`test_recherche_et_modification()`](tests/integration/test_references.py#L16) | Teste la recherche des clients et des livreurs, les filtres, la pagination et les modifications. Vérifie l’unicité des e-mails des clients et des codes postaux, puis la suppression des fiches sans lien actif. |
| [`test_references_protegees()`](tests/integration/test_references.py#L40) | Vérifie qu’un colis protège les fiches associées et bloque le changement de zone du livreur tant qu’il reste à livrer. Le véhicule peut changer. Le changement de zone devient possible après suppression du colis. |

### [`tests/integration/test_colis.py`](tests/integration/test_colis.py) · Nouveau

Teste la création, les corrections, les affectations, les changements de statut et la recherche de colis.

| Fonction ou méthode | Rôle |
|---|---|
| [`test_creation_et_suivi()`](tests/integration/test_colis.py#L6) | Vérifie les valeurs initiales `CREE` et `NORMALE`, l’absence de livreur, le format du poids et du numéro de suivi, puis le premier événement. Contrôle les champs protégés et l’absence du chemin de preuve dans le suivi. |
| [`test_creation_invalide()`](tests/integration/test_colis.py#L27) | Essaie des poids invalides et des identifiants inconnus d’expéditeur, de destinataire ou de zone. Vérifie qu’aucun colis n’a été enregistré. |
| [`test_correction_partielle()`](tests/integration/test_colis.py#L40) | Modifie uniquement le poids et contrôle les autres champs. Vérifie qu’une demande vide ou un destinataire inconnu ne change pas le colis. |
| [`test_affectation_et_changement_de_zone()`](tests/integration/test_colis.py#L48) | Essaie un livreur inconnu puis un livreur hors zone. Vérifie l’affectation, la réaffectation, l’annulation lors du changement de zone et la suppression de l’historique avec le colis. |
| [`test_transitions_et_reaffectation()`](tests/integration/test_colis.py#L73) | Vérifie les refus de saut, de retour en arrière et d’intervention d’un livreur non affecté. Contrôle le commentaire, la réaffectation et le blocage des corrections et de la suppression après collecte. |
| [`test_filtres_tri_et_pagination()`](tests/integration/test_colis.py#L95) | Compare les numéros de suivi et teste la recherche, le tri par priorité, les pages, les filtres combinés et les résultats propres à chaque livreur ou expéditeur. |

### [`tests/integration/test_livraison.py`](tests/integration/test_livraison.py) · Nouveau

Teste le dépôt et le remplacement des preuves, la confirmation de livraison et la gestion des échecs d’enregistrement.

| Fonction ou méthode | Rôle |
|---|---|
| [`photo()`](tests/integration/test_livraison.py#L15) | Crée une petite image PNG en mémoire et la place dans le champ `file` du formulaire de test. |
| [`test_depot_hors_transit()`](tests/integration/test_livraison.py#L21) | Vérifie que le dépôt avant `EN_TRANSIT` renvoie `409` et que la tentative d’un livreur non affecté renvoie `403`. |
| [`test_fichiers_invalides()`](tests/integration/test_livraison.py#L27) | Essaie un fichier vide, une image invalide, un PDF invalide, un type interdit et un fichier trop volumineux. Vérifie qu’aucune preuve n’est conservée et que la livraison reste bloquée. |
| [`test_livraison_et_remplacement_preuve()`](tests/integration/test_livraison.py#L41) | Dépose un PNG, le remplace par un PDF et vérifie la suppression du premier fichier. Confirme la livraison, contrôle le suivi et les listes du client, puis vérifie les restrictions après livraison et le changement de zone du livreur. |
| [`test_echec_remplacement_conserve_preuve()`](tests/integration/test_livraison.py#L76) | Simule une panne lors du remplacement. Vérifie que l’ancien fichier et son chemin sont conservés et que le nouveau fichier est retiré. |
| [`fail()`](tests/integration/test_livraison.py#L79) | Dans `test_echec_remplacement_conserve_preuve()`, remplace temporairement `ColisRepository.save()` et lève `RuntimeError` pour simuler un échec d’écriture. |

### [`tests/integration/test_transactions.py`](tests/integration/test_transactions.py) · Nouveau

Vérifie que le colis et son événement sont enregistrés ou annulés ensemble.

| Fonction ou méthode | Rôle |
|---|---|
| [`test_rollback_si_historique_echoue()`](tests/integration/test_transactions.py#L4) | Simule une panne de l’historique pendant une création, puis pendant une affectation. Vérifie qu’aucun colis ni événement supplémentaire ne subsiste, que l’affectation est annulée et que la réponse `500` masque les détails internes. |
| [`fail()`](tests/integration/test_transactions.py#L8) | Dans `test_rollback_si_historique_echoue()`, appelle la méthode d’origine `HistoriqueRepository.save()` puis lève une erreur juste après l’écriture, avant le `commit`. |

### [`tests/unit/test_proof.py`](tests/unit/test_proof.py) · Nouveau

Teste la validation des images directement, sans requête HTTP.

| Fonction ou méthode | Rôle |
|---|---|
| [`test_format_image()`](tests/unit/test_proof.py#L10) | Crée une image JPEG, vérifie que `.JPG` et `.jpeg` sont acceptés, puis contrôle le rejet si l’extension ou le type annoncé ne correspond pas au contenu. |

[Retour au sommaire](#sommaire)

## Essai rapide

Pour lancer les tests, ouvrez PowerShell à la racine du projet et exécutez la commande suivante.

```powershell
.\venv\Scripts\python.exe -m pytest -q
```

Pour essayer les routes, lancez le serveur avec la commande ci-dessous, puis ouvrez [Swagger](http://127.0.0.1:8000/docs). Le fichier [README.md](README.md) propose un exemple complet de livraison.

```powershell
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```
