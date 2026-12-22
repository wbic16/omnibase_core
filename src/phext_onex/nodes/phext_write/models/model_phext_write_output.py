from pydantic import BaseModel, ConfigDict, Field

from phext_onex.models.enum_scroll_write_mode import EnumScrollWriteMode

__all__ = ["ModelPhextWriteOutput"]


class ModelPhextWriteOutput(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    phext: str = Field(min_length=1)
    coordinate: str
    mode: EnumScrollWriteMode
    written: bool = Field(description="True when the store accepted the write")
    bytes_written: int = Field(ge=0, description="UTF-8 bytes the store accepted")
    text: str = Field(description="The text this write contributed; for append, the chunk added")
