import os

from omnibase_core.enums.enum_core_error_code import EnumCoreErrorCode
from omnibase_core.errors.model_onex_error import ModelOnexError

from phext_onex.adapters.adapter_scroll_source_http import AdapterScrollSourceHttp
from phext_onex.nodes.phext_read.models.model_phext_read_input import (
    ModelPhextReadInput,
)
from phext_onex.nodes.phext_read.models.model_phext_read_output import (
    ModelPhextReadOutput,
)
from phext_onex.protocols.protocol_scroll_source import ProtocolScrollSource

__all__ = ["HandlerPhextRead"]

SQ_URL_ENV = "PHEXT_SQ_URL"


class HandlerPhextRead:
    """Read one scroll. Read-only: this node never writes to a phext.

    In tests, pass ``source=`` (the in-memory adapter). From the command
    line the handler builds the HTTP adapter itself from PHEXT_SQ_URL;
    choosing an adapter through deployment settings is not supported by
    the local runner yet (same limit as the walkthrough example).
    """

    def __init__(self, source: ProtocolScrollSource | None = None) -> None:
        if source is None:
            url = os.environ.get(SQ_URL_ENV, "")
            if not url:
                raise ModelOnexError(
                    error_code=EnumCoreErrorCode.CONFIGURATION_ERROR,
                    message=f"{SQ_URL_ENV} is not set",
                )
            source = AdapterScrollSourceHttp(url)
        self._source = source

    def handle(self, request: ModelPhextReadInput) -> ModelPhextReadOutput:
        scroll = self._source.get_scroll(request.phext, request.coordinate)
        if (scroll.phext, scroll.coordinate) != (request.phext, request.coordinate):
            # A well-formed answer can still answer the wrong question,
            # whichever adapter gave it.
            raise ModelOnexError(
                error_code=EnumCoreErrorCode.OPERATION_FAILED,
                message="the scroll source answered about a different coordinate",
                phext=request.phext,
                coordinate=request.coordinate,
                answered_phext=scroll.phext,
                answered_coordinate=scroll.coordinate,
            )
        return ModelPhextReadOutput(
            phext=scroll.phext,
            coordinate=scroll.coordinate,
            found=True,
            text=scroll.text,
        )
