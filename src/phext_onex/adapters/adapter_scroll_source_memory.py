from collections.abc import Mapping

from omnibase_core.enums.enum_core_error_code import EnumCoreErrorCode
from omnibase_core.errors.model_onex_error import ModelOnexError

from phext_onex.models.model_scroll import ModelScroll

__all__ = ["AdapterScrollSourceMemory"]


class AdapterScrollSourceMemory:
    """In-memory scroll source, keyed by (phext, coordinate). For tests and demos.

    The mapping is kept by reference, not copied: share one dict with
    AdapterScrollSinkMemory and writes through the sink are reads
    through this source — the write->read roundtrip.
    """

    def __init__(self, scrolls: Mapping[tuple[str, str], ModelScroll]) -> None:
        self._scrolls = scrolls

    def get_scroll(self, phext: str, coordinate: str) -> ModelScroll:
        try:
            return self._scrolls[(phext, coordinate)]
        except KeyError as exc:
            raise ModelOnexError(
                error_code=EnumCoreErrorCode.NOT_FOUND,
                message="the scroll source holds no scroll at this coordinate",
                phext=phext,
                coordinate=coordinate,
            ) from exc
