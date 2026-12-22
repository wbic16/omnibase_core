from typing import Protocol, runtime_checkable

from phext_onex.models.enum_scroll_write_mode import EnumScrollWriteMode
from phext_onex.models.model_scroll_write import ModelScrollWrite

__all__ = ["ProtocolScrollSink"]


@runtime_checkable
class ProtocolScrollSink(Protocol):
    """Put text into a phext store at one coordinate in one phext.

    The write-side companion to ProtocolScrollSource. An implementation
    raises ModelOnexError and nothing else: NETWORK_ERROR when the store
    cannot be reached, OPERATION_FAILED when it answers with something
    unusable, and CONFIGURATION_ERROR when the sink itself is mis-set-up.

    An implementation does not need to check that the receipt it returns
    is about the coordinate asked for. The handler does, for every
    implementation.
    """

    def put_scroll(
        self, phext: str, coordinate: str, text: str, mode: EnumScrollWriteMode
    ) -> ModelScrollWrite:
        """Write ``text`` at ``coordinate`` in ``phext``; return the receipt."""
        ...
