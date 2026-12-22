import pytest
from omnibase_core.enums.enum_core_error_code import EnumCoreErrorCode
from omnibase_core.errors.model_onex_error import ModelOnexError

from phext_onex.adapters.adapter_scroll_source_memory import AdapterScrollSourceMemory
from phext_onex.models.model_scroll import ModelScroll
from phext_onex.nodes.phext_read.handlers.handler_phext_read import HandlerPhextRead
from phext_onex.nodes.phext_read.models.model_phext_read_input import (
    ModelPhextReadInput,
)

SOURCE = AdapterScrollSourceMemory(
    {
        ("emise.phext", "1.1.1/1.1.1/1.1.1"): ModelScroll(
            phext="emise.phext",
            coordinate="1.1.1/1.1.1/1.1.1",
            text="incipit",
        ),
        # Stored under the second coordinate, but the scroll itself names
        # the first: a well-formed answer to the wrong question.
        ("emise.phext", "1.1.1/1.2.1/1.1.1"): ModelScroll(
            phext="emise.phext",
            coordinate="1.1.1/1.1.1/1.1.1",
            text="mislabeled",
        ),
    }
)


def test_a_known_coordinate_reads_back() -> None:
    out = HandlerPhextRead(source=SOURCE).handle(
        ModelPhextReadInput(phext="emise.phext", coordinate="1.1.1/1.1.1/1.1.1")
    )
    assert (out.found, out.text) == (True, "incipit")


def test_an_unknown_coordinate_is_a_failed_read() -> None:
    with pytest.raises(ModelOnexError) as raised:
        HandlerPhextRead(source=SOURCE).handle(
            ModelPhextReadInput(phext="emise.phext", coordinate="9.9.9/9.9.9/9.9.9")
        )
    assert raised.value.error_code == EnumCoreErrorCode.NOT_FOUND


def test_a_mislabeled_scroll_is_rejected() -> None:
    with pytest.raises(ModelOnexError) as raised:
        HandlerPhextRead(source=SOURCE).handle(
            ModelPhextReadInput(phext="emise.phext", coordinate="1.1.1/1.2.1/1.1.1")
        )
    assert raised.value.error_code == EnumCoreErrorCode.OPERATION_FAILED


def test_an_unreachable_sq_is_a_failed_read(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PHEXT_SQ_URL", "http://127.0.0.1:9")
    with pytest.raises(ModelOnexError) as raised:
        HandlerPhextRead().handle(
            ModelPhextReadInput(phext="emise.phext", coordinate="1.1.1/1.1.1/1.1.1")
        )
    assert raised.value.error_code == EnumCoreErrorCode.NETWORK_ERROR


def test_a_missing_address_is_a_configuration_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("PHEXT_SQ_URL", raising=False)
    with pytest.raises(ModelOnexError) as raised:
        HandlerPhextRead()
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
        HandlerPhextRead()
    assert raised.value.error_code == EnumCoreErrorCode.CONFIGURATION_ERROR


def test_a_malformed_address_is_not_repeated_in_the_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("PHEXT_SQ_URL", "http://user:made-up-token@:18999")
    with pytest.raises(ModelOnexError) as raised:
        HandlerPhextRead()
    assert "made-up-token" not in str(raised.value)
    assert "made-up-token" not in str(raised.value.context)


def test_a_malformed_coordinate_is_rejected_by_the_model() -> None:
    with pytest.raises(ValueError):
        ModelPhextReadInput(phext="emise.phext", coordinate="1.1.1")


def test_an_empty_phext_name_is_rejected_by_the_model() -> None:
    with pytest.raises(ValueError):
        ModelPhextReadInput(phext="", coordinate="1.1.1/1.1.1/1.1.1")
