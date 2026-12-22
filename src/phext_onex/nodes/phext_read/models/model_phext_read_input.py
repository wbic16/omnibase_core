from pydantic import BaseModel, ConfigDict, Field, field_validator

from phext_onex.models.model_scroll import validate_coordinate

__all__ = ["ModelPhextReadInput"]


class ModelPhextReadInput(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    phext: str = Field(min_length=1, description="Name of the phext to read, e.g. emise.phext")
    coordinate: str = Field(description="9D coordinate to read, e.g. 1.1.1/1.1.1/1.1.1")

    @field_validator("coordinate")
    @classmethod
    def _coordinate_is_well_formed(cls, value: str) -> str:
        return validate_coordinate(value)
