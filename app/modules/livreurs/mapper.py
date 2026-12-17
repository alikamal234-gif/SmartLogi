from app.modules.livreurs.models import Livreur

from app.modules.livreurs.schemas import (
    LivreurCreate,
    LivreurUpdate,
    LivreurResponse
)


class LivreurMapper:

    @staticmethod
    def to_model(schema: LivreurCreate) -> Livreur:

        return Livreur(
            nom=schema.nom,
            prenom=schema.prenom,
            telephone=schema.telephone,
            vehicule=schema.vehicule,
            id_zone=schema.id_zone
        )

    @staticmethod
    def to_response(livreur: Livreur) -> LivreurResponse:

        return LivreurResponse.model_validate(livreur)

    @staticmethod
    def update_model(
        livreur: Livreur,
        schema: LivreurUpdate
    ) -> Livreur:

        livreur.nom = schema.nom
        livreur.prenom = schema.prenom
        livreur.telephone = schema.telephone
        livreur.vehicule = schema.vehicule
        livreur.id_zone = schema.id_zone

        return livreur