"""The tests every ProtocolScrollSink adapter must pass.

Same shape as the source suite: the http fixture runs the local SQ stub
on a free port, the memory sink shares one dict with a memory source.
All writes here use a scratch phext and scratch coordinates — the stub's
scroll table is process-global, and the read suite's scrolls must not
be clobbered.
"""

import threading
from collections.abc import Iterator

import pytest
from omnibase_core.enums.enum_core_error_code import EnumCoreErrorCode
from omnibase_core.errors.model_onex_error import ModelOnexError

from phext_onex.adapters.adapter_scroll_sink_http import AdapterScrollSinkHttp
from phext_onex.adapters.adapter_scroll_sink_memory import AdapterScrollSinkMemory
from phext_onex.adapters.adapter_scroll_source_http import AdapterScrollSourceHttp
from phext_onex.adapters.adapter_scroll_source_memory import AdapterScrollSourceMemory
from phext_onex.local_sq_stub import make_server
from phext_onex.models.enum_scroll_write_mode import EnumScrollWriteMode
from phext_onex.models.model_scroll import ModelScroll
from phext_onex.protocols.protocol_scroll_sink import ProtocolScrollSink
from phext_onex.protocols.protocol_scroll_source import ProtocolScrollSource

PHEXT = "scratch.phext"
COORD = "5.5.5/5.5.5/5.5.5"
COORD2 = "5.5.5/5.5.5/5.5.6"


@pytest.fixture(params=["memory", "http"])
def sink_and_source(
    request: pytest.FixtureRequest,
) -> Iterator[tuple[ProtocolScrollSink, ProtocolScrollSource]]:
    if request.param == "memory":
        store: dict[tuple[str, str], ModelScroll] = {}
        yield AdapterScrollSinkMemory(store), AdapterScrollSourceMemory(store)
        return
    server = make_server(0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        yield AdapterScrollSinkHttp(base), AdapterScrollSourceHttp(base)
    finally:
        server.shutdown()
        server.server_close()


def test_replace_creates_a_scroll_that_reads_back(
    sink_and_source: tuple[ProtocolScrollSink, ProtocolScrollSource],
) -> None:
    sink, source = sink_and_source
    receipt = sink.put_scroll(PHEXT, COORD, "first draft", EnumScrollWriteMode.REPLACE)
    assert receipt.bytes_written == len("first draft".encode("utf-8"))
    assert source.get_scroll(PHEXT, COORD).text == "first draft"


def test_replace_overwrites_the_whole_scroll(
    sink_and_source: tuple[ProtocolScrollSink, ProtocolScrollSource],
) -> None:
    sink, source = sink_and_source
    sink.put_scroll(PHEXT, COORD, "old text", EnumScrollWriteMode.REPLACE)
    sink.put_scroll(PHEXT, COORD, "new", EnumScrollWriteMode.REPLACE)
    assert source.get_scroll(PHEXT, COORD).text == "new"


def test_append_adds_to_an_existing_scroll(
    sink_and_source: tuple[ProtocolScrollSink, ProtocolScrollSource],
) -> None:
    sink, source = sink_and_source
    sink.put_scroll(PHEXT, COORD, "head ", EnumScrollWriteMode.REPLACE)
    receipt = sink.put_scroll(PHEXT, COORD, "tail", EnumScrollWriteMode.APPEND)
    assert receipt.bytes_written == 4
    assert source.get_scroll(PHEXT, COORD).text == "head tail"


def test_append_to_an_empty_coordinate_creates_the_scroll(
    sink_and_source: tuple[ProtocolScrollSink, ProtocolScrollSource],
) -> None:
    sink, source = sink_and_source
    sink.put_scroll(PHEXT, COORD2, "born by append", EnumScrollWriteMode.APPEND)
    assert source.get_scroll(PHEXT, COORD2).text == "born by append"


def test_a_write_to_an_unknown_phext_creates_it(
    sink_and_source: tuple[ProtocolScrollSink, ProtocolScrollSource],
) -> None:
    # Live SQ creates the phext on write (select of the same name would
    # have failed beforehand). The stub mimics this; memory trivially can.
    sink, source = sink_and_source
    sink.put_scroll("brand-new.phext", COORD, "genesis", EnumScrollWriteMode.REPLACE)
    assert source.get_scroll("brand-new.phext", COORD).text == "genesis"


def test_bytes_written_counts_utf8_not_characters(
    sink_and_source: tuple[ProtocolScrollSink, ProtocolScrollSource],
) -> None:
    sink, _source = sink_and_source
    receipt = sink.put_scroll(PHEXT, COORD, "héllo", EnumScrollWriteMode.REPLACE)
    assert receipt.bytes_written == len("héllo".encode("utf-8")) == 6


@pytest.fixture()
def http_sink() -> Iterator[AdapterScrollSinkHttp]:
    server = make_server(0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield AdapterScrollSinkHttp(f"http://127.0.0.1:{server.server_port}")
    finally:
        server.shutdown()
        server.server_close()


def test_http_the_phext_suffix_is_stripped(http_sink: AdapterScrollSinkHttp) -> None:
    # Callers name the file (scratch.phext); SQ wants the bare name.
    with_suffix = http_sink.put_scroll("scratch.phext", COORD, "x", EnumScrollWriteMode.REPLACE)
    without_suffix = http_sink.put_scroll("scratch", COORD, "x", EnumScrollWriteMode.REPLACE)
    assert with_suffix.bytes_written == without_suffix.bytes_written == 1


def test_no_vendor_exception_escapes_from_an_unreachable_sink() -> None:
    sink = AdapterScrollSinkHttp("http://127.0.0.1:9")
    with pytest.raises(ModelOnexError) as raised:
        sink.put_scroll(PHEXT, COORD, "x", EnumScrollWriteMode.REPLACE)
    assert raised.value.error_code == EnumCoreErrorCode.NETWORK_ERROR
