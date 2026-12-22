from collections.abc import MutableMapping

from phext_onex.models.enum_scroll_write_mode import EnumScrollWriteMode
from phext_onex.models.model_scroll import ModelScroll
from phext_onex.models.model_scroll_write import ModelScrollWrite

__all__ = ["AdapterScrollSinkMemory"]


class AdapterScrollSinkMemory:
    """In-memory scroll sink, keyed by (phext, coordinate). For tests and demos.

    Share one dict with AdapterScrollSourceMemory and writes through this
    sink are reads through that source — the write->read roundtrip.
    """

    def __init__(self, scrolls: MutableMapping[tuple[str, str], ModelScroll]) -> None:
        self._scrolls = scrolls

    def put_scroll(
        self, phext: str, coordinate: str, text: str, mode: EnumScrollWriteMode
    ) -> ModelScrollWrite:
        key = (phext, coordinate)
        if mode is EnumScrollWriteMode.APPEND and key in self._scrolls:
            merged = self._scrolls[key].text + text
            self._scrolls[key] = ModelScroll(phext=phext, coordinate=coordinate, text=merged)
        else:
            self._scrolls[key] = ModelScroll(phext=phext, coordinate=coordinate, text=text)
        return ModelScrollWrite(
            phext=phext,
            coordinate=coordinate,
            mode=mode,
            text=text,
            bytes_written=len(text.encode("utf-8")),
        )
