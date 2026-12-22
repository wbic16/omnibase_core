from typing import Protocol, runtime_checkable

from phext_onex.models.model_scroll import ModelScroll

__all__ = ["ProtocolScrollSource"]


@runtime_checkable
class ProtocolScrollSource(Protocol):
    """Ask a phext store for the scroll at one coordinate in one phext.

    An implementation raises ModelOnexError and nothing else:
    NOT_FOUND when the store holds no scroll at that coordinate,
    NETWORK_ERROR when the store cannot be reached, and
    OPERATION_FAILED when it answers with something unusable.

    An implementation does not need to check that the scroll it returns
    is about the coordinate asked for. The handler does, for every
    implementation.
    """

    def get_scroll(self, phext: str, coordinate: str) -> ModelScroll:
        """Return the scroll at ``coordinate`` in ``phext``."""
        ...
