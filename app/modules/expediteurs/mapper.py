from app.modules.expediteurs.models import ClientExpediteur

from app.modules.expediteurs.schemas import (
    ClientExpediteurCreate,
    ClientExpediteurUpdate,
    ClientExpediteurResponse
)


class ClientExpediteurMapper:

    @staticmethod
    def to_model(schema: ClientExpediteurCreate) -> ClientExpediteur:

        return ClientExpediteur(
            nom=schema.nom,
            prenom=schema.prenom,
            email=schema.email,
            telephone=schema.telephone,
            adresse=schema.adresse
        )

    @staticmethod
    def to_response(client: ClientExpediteur) -> ClientExpediteurResponse:

        return ClientExpediteurResponse.model_validate(client)

    @staticmethod
    def update_model(
        client: ClientExpediteur,
        schema: ClientExpediteurUpdate
    ) -> ClientExpediteur:

        client.nom = schema.nom
        client.prenom = schema.prenom
        client.email = schema.email
        client.telephone = schema.telephone
        client.adresse = schema.adresse

        return client