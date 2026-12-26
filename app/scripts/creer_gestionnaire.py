import argparse
from getpass import getpass

from pydantic import EmailStr, TypeAdapter, ValidationError
from sqlalchemy.exc import IntegrityError

# Enregistrer les modèles liés avant d'utiliser la session SQLAlchemy.
import app.modules.colis.models
import app.modules.destinataires.models
import app.modules.expediteurs.models
import app.modules.historique.models
import app.modules.livreurs.models
import app.modules.zones.models
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.modules.utilisateurs.model import RoleUtilisateur, Utilisateur
from app.modules.utilisateurs.repository import UtilisateurRepository


def main():
    parser = argparse.ArgumentParser(description="Créer un compte gestionnaire")
    parser.add_argument("--email", required=True)
    args = parser.parse_args()

    try:
        email = TypeAdapter(EmailStr).validate_python(args.email.strip().lower())
    except ValidationError:
        parser.error("Email invalide.")

    password = getpass("Mot de passe : ")
    if password != getpass("Confirmer le mot de passe : "):
        parser.error("Les mots de passe ne correspondent pas.")
    if len(password) < 8 or len(password.encode("utf-8")) > 72:
        parser.error("Le mot de passe doit contenir au moins 8 caractères et au plus 72 octets.")

    with SessionLocal() as db:
        repository = UtilisateurRepository(db)
        if repository.get_by_email(email):
            parser.error("Cet email est déjà utilisé.")

        gestionnaire = Utilisateur(
            email=email,
            mot_de_passe_hash=hash_password(password),
            role=RoleUtilisateur.GESTIONNAIRE
        )
        try:
            repository.add(gestionnaire)
        except IntegrityError:
            db.rollback()
            parser.error("Impossible de créer le compte, vérifiez l'email.")

    print("Gestionnaire créé avec succès.")


if __name__ == "__main__":
    main()
