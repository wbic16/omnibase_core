import pytest
from omnibase_core.enums.enum_core_error_code import EnumCoreErrorCode
from omnibase_core.errors.model_onex_error import ModelOnexError

from phext_onex.adapters.adapter_scroll_sink_memory import AdapterScrollSinkMemory
from phext_onex.adapters.adapter_scroll_source_memory import AdapterScrollSourceMemory
from phext_onex.models.enum_scroll_write_mode import EnumScrollWriteMode
from phext_onex.models.model_scroll import ModelScroll
from phext_onex.models.model_scroll_write import ModelScrollWrite
from phext_onex.nodes.phext_read.handlers.handler_phext_read import HandlerPhextRead
from phext_onex.nodes.phext_read.models.model_phext_read_input import ModelPhextReadInput
from phext_onex.nodes.phext_write.handlers.handler_phext_write import HandlerPhextWrite
from phext_onex.nodes.phext_write.models.model_phext_write_input import (
    ModelPhextWriteInput,
)

HANDOFF = "handoff: the build is at the ranch; pick it up from the scroll, not the chat."
COORD = "2.2.2/2.2.2/2.2.2"


def _store() -> dict[tuple[str, str], ModelScroll]:
    return {}


def test_a_write_reads_back_through_a_fresh_read_handler() -> None:
    # Jonah's proposed joint first step, in miniature: one agent leaves a
    # handoff note in a phext; a fresh reader — new handler, no shared
    # state beyond the store — reads that exact note back.
    store = _store()
    out = HandlerPhextWrite(sink=AdapterScrollSinkMemory(store)).handle(
        ModelPhextWriteInput(phext="emise.phext", coordinate=COORD, text=HANDOFF)
    )
    assert out.written is True
    assert out.bytes_written == len(HANDOFF.encode("utf-8"))
    read = HandlerPhextRead(source=AdapterScrollSourceMemory(store)).handle(
        ModelPhextReadInput(phext="emise.phext", coordinate=COORD)
    )
    assert read.found is True
    assert read.text == HANDOFF


def test_append_mode_extends_what_a_reader_sees() -> None:
    store = _store()
    write = HandlerPhextWrite(sink=AdapterScrollSinkMemory(store))
    write.handle(ModelPhextWriteInput(phext="emise.phext", coordinate=COORD, text="one "))
    write.handle(
        ModelPhextWriteInput(
            phext="emise.phext",
            coordinate=COORD,
            text="two",
            mode=EnumScrollWriteMode.APPEND,
        )
    )
    read = HandlerPhextRead(source=AdapterScrollSourceMemory(store)).handle(
        ModelPhextReadInput(phext="emise.phext", coordinate=COORD)
    )
    assert read.text == "one two"


class _MislabeledSink:
    """Receipts a write to a different coordinate than the one asked for."""

    def put_scroll(
        self, phext: str, coordinate: str, text: str, mode: EnumScrollWriteMode
    ) -> ModelScrollWrite:
        return ModelScrollWrite(
            phext=phext,
            coordinate="9.9.9/9.9.9/9.9.9",
            mode=mode,
            text=text,
            bytes_written=len(text.encode("utf-8")),
        )


def test_a_mislabeled_receipt_is_rejected() -> None:
    with pytest.raises(ModelOnexError) as raised:
        HandlerPhextWrite(sink=_MislabeledSink()).handle(
            ModelPhextWriteInput(phext="emise.phext", coordinate=COORD, text="x")
        )
    assert raised.value.error_code == EnumCoreErrorCode.OPERATION_FAILED


def test_an_unreachable_sq_is_a_failed_write(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PHEXT_SQ_URL", "http://127.0.0.1:9")
    with pytest.raises(ModelOnexError) as raised:
        HandlerPhextWrite().handle(
            ModelPhextWriteInput(phext="emise.phext", coordinate=COORD, text="x")
        )
    assert raised.value.error_code == EnumCoreErrorCode.NETWORK_ERROR


def test_a_missing_address_is_a_configuration_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("PHEXT_SQ_URL", raising=False)
    with pytest.raises(ModelOnexError) as raised:
        HandlerPhextWrite()
    assert raised.value.error_code == EnumCoreErrorCode.CONFIGURATION_ERROR


MALFORMED_ADDRESSES = [
    "sq.internal",
    "http://:18999",
    "http://[::1",
    "http://sq.internal:port",
    "http://sq.internal/api?region=west",
    "http://sq.internal/api#top",
]


@pytest.mark.parametrize("address", MALFORMED_ADDRESSES)
def test_a_malformed_address_is_a_configuration_error(
    monkeypatch: pytest.MonkeyPatch, address: str
) -> None:
    monkeypatch.setenv("PHEXT_SQ_URL", address)
    with pytest.raises(ModelOnexError) as raised:
        HandlerPhextWrite()
    assert raised.value.error_code == EnumCoreErrorCode.CONFIGURATION_ERROR


def test_a_malformed_address_is_not_repeated_in_the_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("PHEXT_SQ_URL", "http://user:made-up-token@:18999")
    with pytest.raises(ModelOnexError) as raised:
        HandlerPhextWrite()
    assert "made-up-token" not in str(raised.value)
    assert "made-up-token" not in str(raised.value.context)


def test_a_malformed_coordinate_is_rejected_by_the_model() -> None:
    with pytest.raises(ValueError):
        ModelPhextWriteInput(phext="emise.phext", coordinate="1.1.1", text="x")


def test_an_unknown_mode_is_rejected_by_the_model() -> None:
    with pytest.raises(ValueError):
        ModelPhextWriteInput(
            phext="emise.phext", coordinate=COORD, text="x", mode="overwrite"
        )


def test_an_empty_phext_name_is_rejected_by_the_model() -> None:
    with pytest.raises(ValueError):
        ModelPhextWriteInput(phext="", coordinate=COORD, text="x")
