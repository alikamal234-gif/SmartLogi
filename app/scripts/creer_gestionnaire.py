import argparse
from getpass import getpass

from sqlalchemy.exc import IntegrityError

from app.core.database import SessionLocal
from app.core.security import hash_password

from app.modules.utilisateurs.model import (
    Utilisateur,
    RoleUtilisateur
)

from app.modules.utilisateurs.repository import (
    UtilisateurRepository
)
import app.modules.livreurs.models
import app.modules.expediteurs.models
import app.modules.colis.models
import app.modules.zones.models
import app.modules.destinataires.models
import app.modules.historique.models
def main():

    parser = argparse.ArgumentParser(
        description="Créer un compte gestionnaire"
    )

    parser.add_argument("--email", required=True)

    args = parser.parse_args()

    email = args.email.strip().lower()

    if not email:
        print("Email invalide.")
        return

    password = getpass("Mot de passe : ")
    confirmation = getpass("Confirmer le mot de passe : ")

    if password != confirmation:
        print("Les mots de passe ne correspondent pas.")
        return

    if len(password) < 8:
        print("Le mot de passe doit contenir au moins 8 caractères.")
        return

    if len(password.encode("utf-8")) > 72:
        print("Le mot de passe ne doit pas dépasser 72 octets.")
        return

    db = SessionLocal()

    try:

        repository = UtilisateurRepository(db)

        if repository.get_by_email(email):
            print("Cet email est déjà utilisé.")
            return

        utilisateur = Utilisateur(
            email=email,
            mot_de_passe_hash=hash_password(password),
            role=RoleUtilisateur.GESTIONNAIRE,
            id_livreur=None,
            id_client_expediteur=None
        )

        repository.add(utilisateur)

        print("Gestionnaire créé avec succès.")

    except IntegrityError:

        db.rollback()
        print("Impossible de créer le compte : conflit de données.")

    finally:

        db.close()


if __name__ == "__main__":
    main()