"""The tests every ProtocolScrollSource adapter must pass.

The http_source fixture runs the local SQ stub (phext_onex.local_sq_stub)
on a free port; the memory source holds the same two scrolls.
"""

from collections.abc import Iterator

import pytest
from omnibase_core.enums.enum_core_error_code import EnumCoreErrorCode
from omnibase_core.errors.model_onex_error import ModelOnexError

from phext_onex.adapters.adapter_scroll_source_http import AdapterScrollSourceHttp
from phext_onex.adapters.adapter_scroll_source_memory import AdapterScrollSourceMemory
from phext_onex.local_sq_stub import SCROLLS, make_server
from phext_onex.models.model_scroll import ModelScroll
from phext_onex.protocols.protocol_scroll_source import ProtocolScrollSource


@pytest.fixture(params=["memory", "http"])
def source(request: pytest.FixtureRequest) -> Iterator[ProtocolScrollSource]:
    if request.param == "memory":
        yield AdapterScrollSourceMemory(
            {key: ModelScroll(phext=key[0], coordinate=key[1], text=text)
             for key, text in SCROLLS.items()}
        )
        return
    server = make_server(0)
    import threading

    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield AdapterScrollSourceHttp(f"http://127.0.0.1:{server.server_port}")
    finally:
        server.shutdown()
        server.server_close()


def test_a_known_coordinate_reads_back(source: ProtocolScrollSource) -> None:
    scroll = source.get_scroll("emise.phext", "1.1.1/1.1.1/1.1.1")
    assert scroll.text == SCROLLS[("emise.phext", "1.1.1/1.1.1/1.1.1")]


def test_an_unknown_coordinate_is_not_found(source: ProtocolScrollSource) -> None:
    with pytest.raises(ModelOnexError) as raised:
        source.get_scroll("emise.phext", "9.9.9/9.9.9/9.9.9")
    assert raised.value.error_code == EnumCoreErrorCode.NOT_FOUND


def test_no_vendor_exception_escapes(source: ProtocolScrollSource) -> None:
    # Whatever the store does with a bad request, the caller only ever
    # sees ModelOnexError from an adapter.
    with pytest.raises(ModelOnexError):
        source.get_scroll("no-such.phext", "9.9.9/9.9.9/9.9.9")


@pytest.fixture()
def http_source() -> Iterator[AdapterScrollSourceHttp]:
    server = make_server(0)
    import threading

    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield AdapterScrollSourceHttp(f"http://127.0.0.1:{server.server_port}")
    finally:
        server.shutdown()
        server.server_close()


def test_http_an_unknown_phext_is_an_operation_failure(
    http_source: AdapterScrollSourceHttp,
) -> None:
    # Live SQ answers an unknown phext name with 503 SegmentFault text.
    with pytest.raises(ModelOnexError) as raised:
        http_source.get_scroll("no-such.phext", "1.1.1/1.1.1/1.1.1")
    assert raised.value.error_code == EnumCoreErrorCode.OPERATION_FAILED


def test_http_the_phext_suffix_is_stripped(http_source: AdapterScrollSourceHttp) -> None:
    # Callers name the file (emise.phext); SQ wants the bare name (emise).
    with_suffix = http_source.get_scroll("emise.phext", "1.1.1/1.1.1/1.1.1")
    without_suffix = http_source.get_scroll("emise", "1.1.1/1.1.1/1.1.1")
    assert with_suffix.text == without_suffix.text
