from app.modules.destinataires.models import Destinataire

from app.modules.destinataires.schemas import (
    DestinataireCreate,
    DestinataireUpdate,
    DestinataireResponse
)


class DestinataireMapper:

    @staticmethod
    def to_model(schema: DestinataireCreate) -> Destinataire:

        return Destinataire(
            nom=schema.nom,
            prenom=schema.prenom,
            email=schema.email,
            telephone=schema.telephone,
            adresse=schema.adresse
        )

    @staticmethod
    def to_response(destinataire: Destinataire) -> DestinataireResponse:

        return DestinataireResponse.model_validate(destinataire)

    @staticmethod
    def update_model(
        destinataire: Destinataire,
        schema: DestinataireUpdate
    ) -> Destinataire:

        destinataire.nom = schema.nom
        destinataire.prenom = schema.prenom
        destinataire.email = schema.email
        destinataire.telephone = schema.telephone
        destinataire.adresse = schema.adresse

        return destinataire