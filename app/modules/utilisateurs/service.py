from app.core.security import (
    verify_password,
    create_access_token
)

from app.modules.utilisateurs.repository import (
    UtilisateurRepository
)

from app.modules.utilisateurs.shemas import TokenResponse

from app.modules.utilisateurs.exceptions import (
    IdentifiantsInvalidesException
)


class UtilisateurService:

    def __init__(self, repository: UtilisateurRepository):

        self.repository = repository

    def login(self, email: str, password: str) -> TokenResponse:

        utilisateur = self.repository.get_by_email(email)

        if utilisateur is None:
            raise IdentifiantsInvalidesException()

        if not verify_password(
            password,
            utilisateur.mot_de_passe_hash
        ):
            raise IdentifiantsInvalidesException()

        access_token = create_access_token(
            utilisateur_id=utilisateur.id,
            role=utilisateur.role.value
        )

        return TokenResponse(
            access_token=access_token
        )