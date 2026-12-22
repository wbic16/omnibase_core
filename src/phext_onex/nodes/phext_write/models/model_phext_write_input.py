from pydantic import BaseModel, ConfigDict, Field, field_validator

from phext_onex.models.enum_scroll_write_mode import EnumScrollWriteMode
from phext_onex.models.model_scroll import validate_coordinate

__all__ = ["ModelPhextWriteInput"]


class ModelPhextWriteInput(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    phext: str = Field(min_length=1, description="Name of the phext to write, e.g. emise.phext")
    coordinate: str = Field(description="9D coordinate to write, e.g. 1.1.1/1.1.1/1.1.1")
    text: str = Field(description="The text to write: the whole scroll for replace, the chunk to add for append")
    mode: EnumScrollWriteMode = Field(
        default=EnumScrollWriteMode.REPLACE,
        description="replace the scroll at the coordinate, or append to it",
    )

    @field_validator("coordinate")
    @classmethod
    def _coordinate_is_well_formed(cls, value: str) -> str:
        return validate_coordinate(value)
