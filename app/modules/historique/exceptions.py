from app.core.exceptions import SDMSException


class HistoriqueNotFoundException(SDMSException):

    def __init__(self):
        super().__init__("Impossible de consulter l'historique d'un colis inexistant", 404)
