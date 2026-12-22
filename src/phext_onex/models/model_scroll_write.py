from pydantic import BaseModel, ConfigDict, Field, field_validator

from phext_onex.models.enum_scroll_write_mode import EnumScrollWriteMode
from phext_onex.models.model_scroll import validate_coordinate

__all__ = ["ModelScrollWrite"]


class ModelScrollWrite(BaseModel):
    """Receipt for one write: what was asked to land, and that it landed.

    ``text`` is the text this write contributed — the whole scroll for a
    REPLACE, the appended chunk for an APPEND — never a claim about the
    scroll's full resulting contents, which only a read can settle.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    phext: str = Field(min_length=1, description="Name of the phext, e.g. emise.phext")
    coordinate: str = Field(description="9D coordinate, e.g. 1.1.1/1.1.1/1.1.1")
    mode: EnumScrollWriteMode = Field(description="How the write landed")
    text: str = Field(description="The text this write contributed")
    bytes_written: int = Field(ge=0, description="UTF-8 bytes the store accepted")

    @field_validator("coordinate")
    @classmethod
    def _coordinate_is_well_formed(cls, value: str) -> str:
        return validate_coordinate(value)
