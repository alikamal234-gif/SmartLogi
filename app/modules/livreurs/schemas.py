from pydantic import BaseModel, Field, ConfigDict

from app.core.schemas import PartialUpdate


class LivreurBase(BaseModel, extra="forbid"):

    nom: str = Field(min_length=1, max_length=100)
    prenom: str = Field(min_length=1, max_length=100)
    telephone: str = Field(min_length=1, max_length=20)
    vehicule: str = Field(min_length=1, max_length=100)
    id_zone: int = Field(gt=0)


class LivreurCreate(LivreurBase):
    pass


class LivreurUpdate(PartialUpdate):

    nom: str | None = Field(default=None, min_length=1, max_length=100)
    prenom: str | None = Field(default=None, min_length=1, max_length=100)
    telephone: str | None = Field(default=None, min_length=1, max_length=20)
    vehicule: str | None = Field(default=None, min_length=1, max_length=100)
    id_zone: int | None = Field(default=None, gt=0)


class LivreurResponse(LivreurBase):

    id: int

    model_config = ConfigDict(from_attributes=True)
