from app.core.exceptions import SDMSException


class ClientExpediteurNotFoundException(SDMSException):

    def __init__(self):
        super().__init__("Client expéditeur introuvable", 404)


class EmailAlreadyExistsException(SDMSException):

    def __init__(self):
        super().__init__("Email déjà utilisé", 409)


class ClientExpediteurInUseException(SDMSException):

    def __init__(self):
        super().__init__(
            "Le client expéditeur est associé à des colis",
            409
        )