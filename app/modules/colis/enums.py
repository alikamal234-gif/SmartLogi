from enum import Enum


class Statut(str, Enum):

    CREE = "CREE"
    COLLECTE = "COLLECTE"
    EN_STOCK = "EN_STOCK"
    EN_TRANSIT = "EN_TRANSIT"
    LIVRE = "LIVRE"


class Priorite(str, Enum):

    BASSE = "BASSE"
    NORMALE = "NORMALE"
    HAUTE = "HAUTE"