from app.modules.utilisateurs.model import Utilisateur
from app.modules.utilisateurs.shemas import UtilisateurResponse


def to_response(utilisateur: Utilisateur) -> UtilisateurResponse:

    return UtilisateurResponse(
        id=utilisateur.id,
        email=utilisateur.email,
        role=utilisateur.role,
        date_creation=utilisateur.date_creation,
        id_livreur=utilisateur.id_livreur,
        id_client_expediteur=utilisateur.id_client_expediteur
    )