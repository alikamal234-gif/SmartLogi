from app.core.exceptions import ConflictException, NotFoundException, UnauthorizedException


class IdentifiantsInvalidesException(UnauthorizedException):
    def __init__(self):
        super().__init__("Email ou mot de passe incorrect")


class UtilisateurNotFoundException(NotFoundException):
    def __init__(self):
        super().__init__("Utilisateur introuvable")


class EmailAlreadyExistsException(ConflictException):
    def __init__(self):
        super().__init__("Cet email est déjà utilisé")


class CompteAlreadyExistsException(ConflictException):
    def __init__(self):
        super().__init__("Cette fiche possède déjà un compte")


class SelfDeleteNotAllowedException(ConflictException):
    def __init__(self):
        super().__init__("Vous ne pouvez pas supprimer votre propre compte")


class LivreurCompteDeleteNotAllowedException(ConflictException):
    def __init__(self):
        super().__init__("Ce livreur possède des colis non livrés")
