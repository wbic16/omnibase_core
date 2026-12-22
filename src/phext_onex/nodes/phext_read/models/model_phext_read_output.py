from pydantic import BaseModel, ConfigDict, Field

__all__ = ["ModelPhextReadOutput"]


class ModelPhextReadOutput(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    phext: str = Field(min_length=1)
    coordinate: str
    found: bool = Field(description="True when a scroll exists at the coordinate")
    text: str = Field(description="The scroll text; empty when found is False")
