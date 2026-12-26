# Diagramme de classes de SmartLogi

Les sept classes correspondent aux tables PostgreSQL. Une fiche client ou livreur peut exister avant la création de son compte.

```mermaid
classDiagram
    direction TB

    class Utilisateur {
        int id
        string email
        string mot_de_passe_hash
        RoleUtilisateur role
        datetime date_creation
        int id_livreur
        int id_client_expediteur
    }
    class Livreur {
        int id
        string nom
        string prenom
        string telephone
        string vehicule
        int id_zone
    }
    class ClientExpediteur {
        int id
        string nom
        string prenom
        string email
        string telephone
        string adresse
    }
    class Destinataire {
        int id
        string nom
        string prenom
        string email
        string telephone
        string adresse
    }
    class Zone {
        int id
        string nom
        string code_postal
    }
    class Colis {
        int id
        string numero_suivi
        string description
        decimal poids
        Statut statut
        Priorite priorite
        string ville_destination
        datetime date_creation
        string chemin_preuve_livraison
        int id_client_expediteur
        int id_destinataire
        int id_zone
        int id_livreur
    }
    class HistoriqueLivraison {
        int id
        int id_colis
        Statut statut
        datetime date_changement
        string commentaire
    }

    Utilisateur "0..1" -- "0..1" Livreur : compte livreur
    Utilisateur "0..1" -- "0..1" ClientExpediteur : compte client
    Zone "1" -- "0..*" Livreur : regroupe
    Zone "1" -- "0..*" Colis : dessert
    ClientExpediteur "1" -- "0..*" Colis : expédie
    Destinataire "1" -- "0..*" Colis : reçoit
    Livreur "0..1" -- "0..*" Colis : livre
    Colis "1" *-- "0..*" HistoriqueLivraison : conserve
```

## Comptes et fiches

La table `utilisateurs` impose l'unicité de l'email, de `id_livreur` et de `id_client_expediteur`. Les deux clés étrangères utilisent `ON DELETE RESTRICT`. Le service vérifie le lien selon le rôle.

| Rôle | `id_livreur` | `id_client_expediteur` |
|---|---|---|
| `GESTIONNAIRE` | NULL | NULL |
| `LIVREUR` | Fiche obligatoire | NULL |
| `CLIENT` | NULL | Fiche obligatoire |

Le destinataire consulte le suivi public sans compte. Supprimer un compte laisse la fiche métier en place.
