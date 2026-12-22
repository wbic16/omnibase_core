from enum import StrEnum

__all__ = ["EnumScrollWriteMode"]


class EnumScrollWriteMode(StrEnum):
    """How a write lands: REPLACE the whole scroll, or APPEND to it."""

    REPLACE = "replace"
    APPEND = "append"
