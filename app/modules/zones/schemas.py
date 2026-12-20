from pydantic import BaseModel, Field, ConfigDict

from app.core.schemas import PartialUpdate


class ZoneBase(BaseModel, extra="forbid"):

    nom: str = Field(min_length=1, max_length=100)

    code_postal: str = Field(pattern=r"^[0-9]{5}$")


class ZoneCreate(ZoneBase):
    pass


class ZoneUpdate(PartialUpdate):

    nom: str | None = Field(default=None, min_length=1, max_length=100)
    code_postal: str | None = Field(default=None, pattern=r"^[0-9]{5}$")


class ZoneResponse(ZoneBase):

    id: int

    model_config = ConfigDict(from_attributes=True)
