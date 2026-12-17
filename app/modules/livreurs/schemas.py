from pydantic import BaseModel, Field, ConfigDict


class LivreurBase(BaseModel):

    nom: str = Field(min_length=1, max_length=100)
    prenom: str = Field(min_length=1, max_length=100)
    telephone: str = Field(min_length=1, max_length=20)
    vehicule: str = Field(min_length=1, max_length=100)
    id_zone: int = Field(gt=0)


class LivreurCreate(LivreurBase):
    pass


class LivreurUpdate(LivreurBase):
    pass


class LivreurResponse(LivreurBase):

    id: int

    model_config = ConfigDict(from_attributes=True)