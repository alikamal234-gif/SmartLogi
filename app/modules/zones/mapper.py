from app.modules.zones.models import Zone
from app.modules.zones.schemas import (
    ZoneCreate,
    ZoneUpdate,
    ZoneResponse
)


class ZoneMapper:

    @staticmethod
    def to_model(schema: ZoneCreate) -> Zone:

        return Zone(
            nom=schema.nom,
            code_postal=schema.code_postal
        )

    @staticmethod
    def to_response(zone: Zone) -> ZoneResponse:

        return ZoneResponse.model_validate(zone)

    @staticmethod
    def update_model(zone: Zone, schema: ZoneUpdate) -> Zone:

        zone.nom = schema.nom
        zone.code_postal = schema.code_postal

        return zone