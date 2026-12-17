from pydantic import BaseModel, Field, ConfigDict


class ZoneBase(BaseModel):

    nom: str = Field(min_length=1, max_length=100)

    code_postal: str = Field(pattern=r"^[0-9]{5}$")


class ZoneCreate(ZoneBase):
    pass


class ZoneUpdate(ZoneBase):
    pass


class ZoneResponse(ZoneBase):

    id: int

    model_config = ConfigDict(from_attributes=True)