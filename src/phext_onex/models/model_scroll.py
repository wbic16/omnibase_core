import re

from pydantic import BaseModel, ConfigDict, Field, field_validator

__all__ = ["ModelScroll", "COORDINATE_PATTERN"]

# A phext coordinate: three shelves of three dot-separated positive
# integers, shelves separated by slashes, e.g. 1.1.1/1.1.1/1.1.1
COORDINATE_PATTERN = re.compile(
    r"^[1-9][0-9]*\.[1-9][0-9]*\.[1-9][0-9]*/"
    r"[1-9][0-9]*\.[1-9][0-9]*\.[1-9][0-9]*/"
    r"[1-9][0-9]*\.[1-9][0-9]*\.[1-9][0-9]*$"
)


def validate_coordinate(value: str) -> str:
    if not COORDINATE_PATTERN.match(value):
        raise ValueError(
            "coordinate must be nine dot/slash-separated positive integers, "
            "e.g. 1.1.1/1.1.1/1.1.1"
        )
    return value


class ModelScroll(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    phext: str = Field(min_length=1, description="Name of the phext, e.g. emise.phext")
    coordinate: str = Field(description="9D coordinate, e.g. 1.1.1/1.1.1/1.1.1")
    text: str = Field(description="The scroll text stored at the coordinate")

    @field_validator("coordinate")
    @classmethod
    def _coordinate_is_well_formed(cls, value: str) -> str:
        return validate_coordinate(value)

