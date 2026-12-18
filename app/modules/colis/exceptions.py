from app.core.exceptions import SDMSException


class ColisNotFoundException(SDMSException):

    def __init__(self):
        super().__init__("Colis introuvable", 404)


class NumeroSuiviAlreadyExistsException(SDMSException):

    def __init__(self):
        super().__init__("Numéro de suivi déjà utilisé", 409)


class ColisUpdateNotAllowedException(SDMSException):

    def __init__(self):
        super().__init__(
            "Le colis ne peut être modifié que dans le statut CREE",
            409
        )


class ColisDeleteNotAllowedException(SDMSException):

    def __init__(self):
        super().__init__(
            "Le colis ne peut être supprimé que dans le statut CREE",
            409
        )


class ColisAlreadyDeliveredException(SDMSException):

    def __init__(self):
        super().__init__("Le colis est déjà livré", 409)


class ColisAssignmentNotAllowedException(SDMSException):

    def __init__(self):
        super().__init__(
            "Affectation impossible dans le statut actuel du colis",
            409
        )


class LivreurZoneMismatchException(SDMSException):

    def __init__(self):
        super().__init__(
            "Le livreur et le colis doivent appartenir à la même zone",
            422
        )


class LivreurNotAssignedException(SDMSException):

    def __init__(self):
        super().__init__(
            "Ce colis n'est pas affecté à ce livreur",
            403
        )


class InvalidStatusTransitionException(SDMSException):

    def __init__(self, current_status, new_status):
        super().__init__(
            f"Transition interdite de {current_status} vers {new_status}",
            409
        )


class ProofRequiredException(SDMSException):

    def __init__(self):
        super().__init__(
            "Une preuve de livraison est obligatoire",
            422
        )


class ProofUploadNotAllowedException(SDMSException):

    def __init__(self):
        super().__init__(
            "La preuve de livraison ne peut être ajoutée "
            "que dans le statut EN_TRANSIT",
            409
        )


class InvalidProofFormatException(SDMSException):

    def __init__(self):
        super().__init__(
            "Format de fichier invalide. Formats autorisés : JPEG, PNG, PDF",
            422
        )


class ProofSizeExceededException(SDMSException):

    def __init__(self):
        super().__init__(
            "La taille du fichier ne doit pas dépasser 5 Mo",
            422
        )