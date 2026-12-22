import os

from omnibase_core.enums.enum_core_error_code import EnumCoreErrorCode
from omnibase_core.errors.model_onex_error import ModelOnexError

from phext_onex.adapters.adapter_scroll_sink_http import AdapterScrollSinkHttp
from phext_onex.nodes.phext_write.models.model_phext_write_input import (
    ModelPhextWriteInput,
)
from phext_onex.nodes.phext_write.models.model_phext_write_output import (
    ModelPhextWriteOutput,
)
from phext_onex.protocols.protocol_scroll_sink import ProtocolScrollSink

__all__ = ["HandlerPhextWrite"]

SQ_URL_ENV = "PHEXT_SQ_URL"


class HandlerPhextWrite:
    """Write one scroll: replace it whole, or append to it.

    In tests, pass ``sink=`` (the in-memory adapter). From the command
    line the handler builds the HTTP adapter itself from PHEXT_SQ_URL;
    choosing an adapter through deployment settings is not supported by
    the local runner yet (same limit as the phext_read handler).
    """

    def __init__(self, sink: ProtocolScrollSink | None = None) -> None:
        if sink is None:
            url = os.environ.get(SQ_URL_ENV, "")
            if not url:
                raise ModelOnexError(
                    error_code=EnumCoreErrorCode.CONFIGURATION_ERROR,
                    message=f"{SQ_URL_ENV} is not set",
                )
            sink = AdapterScrollSinkHttp(url)
        self._sink = sink

    def handle(self, request: ModelPhextWriteInput) -> ModelPhextWriteOutput:
        receipt = self._sink.put_scroll(
            request.phext, request.coordinate, request.text, request.mode
        )
        if (receipt.phext, receipt.coordinate, receipt.mode, receipt.text) != (
            request.phext,
            request.coordinate,
            request.mode,
            request.text,
        ):
            # A well-formed receipt can still receipt the wrong write,
            # whichever adapter gave it.
            raise ModelOnexError(
                error_code=EnumCoreErrorCode.OPERATION_FAILED,
                message="the scroll sink receipted a different write",
                phext=request.phext,
                coordinate=request.coordinate,
                answered_phext=receipt.phext,
                answered_coordinate=receipt.coordinate,
            )
        return ModelPhextWriteOutput(
            phext=receipt.phext,
            coordinate=receipt.coordinate,
            mode=receipt.mode,
            written=True,
            bytes_written=receipt.bytes_written,
            text=receipt.text,
        )
