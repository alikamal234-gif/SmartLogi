from app.core.exceptions import SDMSException


class LivreurNotFoundException(SDMSException):

    def __init__(self):
        super().__init__("Livreur introuvable", 404)


class LivreurInUseException(SDMSException):

    def __init__(self):
        super().__init__(
            "Le livreur est associé à des colis",
            409
        )


class LivreurZoneChangeException(SDMSException):

    def __init__(self):
        super().__init__(
            "Impossible de changer la zone du livreur : "
            "des colis sont encore en cours de livraison",
            409
        )