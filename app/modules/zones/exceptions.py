from app.core.exceptions import SDMSException


class ZoneNotFoundException(SDMSException):

    def __init__(self):
        super().__init__("Zone introuvable", 404)


class CodePostalAlreadyExistsException(SDMSException):

    def __init__(self):
        super().__init__("Code postal déjà utilisé", 409)


class ZoneInUseException(SDMSException):

    def __init__(self):
        super().__init__(
            "La zone est associée à des livreurs ou des colis",
            409
        )