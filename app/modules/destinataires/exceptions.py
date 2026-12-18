from app.core.exceptions import SDMSException


class DestinataireNotFoundException(SDMSException):

    def __init__(self):
        super().__init__("Destinataire introuvable", 404)


class DestinataireInUseException(SDMSException):

    def __init__(self):
        super().__init__(
            "Le destinataire est associé à des colis",
            409
        )