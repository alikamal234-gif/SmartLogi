from app.core.exceptions import UnauthorizedException


class IdentifiantsInvalidesException(UnauthorizedException):

    def __init__(self):

        super().__init__(
            message="Email ou mot de passe incorrect"
        )