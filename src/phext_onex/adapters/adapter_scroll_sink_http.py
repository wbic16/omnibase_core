import http.client
import re
import urllib.error
import urllib.parse
import urllib.request

from omnibase_core.enums.enum_core_error_code import EnumCoreErrorCode
from omnibase_core.errors.model_onex_error import ModelOnexError

from phext_onex.adapters.adapter_scroll_source_http import _is_http_address
from phext_onex.models.enum_scroll_write_mode import EnumScrollWriteMode
from phext_onex.models.model_scroll_write import ModelScrollWrite

__all__ = ["AdapterScrollSinkHttp"]

_BYTES_REPLY = re.compile(r"^(?:Updated|Inserted) (\d+) bytes$")

# REPLACE replaces the whole scroll; APPEND appends to it. SQ's verbs for
# those are update and insert respectively.
_ENDPOINTS = {
    EnumScrollWriteMode.REPLACE: "update",
    EnumScrollWriteMode.APPEND: "insert",
}


class AdapterScrollSinkHttp:
    """Write scrolls to an SQ server over its REST API.

    POST <base_url>/api/v2/update?c=<coordinate>&p=<phext name>  (replace)
    POST <base_url>/api/v2/insert?c=<coordinate>&p=<phext name>  (append)
    with the scroll text as the raw request body.

    Verified against live SQ on 2026-12-22 (see VALIDATION.md):

    - ``p`` is the phext's bare name, exactly as for select: SQ appends
      ``.phext`` itself, so this adapter strips a trailing ``.phext``.
    - A successful write returns 200 with a plain-text byte count:
      ``Updated N bytes`` / ``Inserted N bytes``, where N is the UTF-8
      length of the body sent. Any other 200 body is unusable.
    - Unlike select, a write to an unknown phext name does **not** fail:
      SQ creates the phext and returns 200. A write can therefore bring
      a phext into being; a read of that same name beforehand would have
      answered 503.
    - Insert to a coordinate holding no scroll creates the scroll with
      exactly the inserted text; insert to a holding coordinate appends.
    """

    def __init__(self, base_url: str, timeout_seconds: float = 5.0) -> None:
        if not _is_http_address(base_url):
            # Same rule as the read adapter: a mistyped address is a setup
            # error, and the address is never repeated in the error,
            # because an address can carry a credential.
            raise ModelOnexError(
                error_code=EnumCoreErrorCode.CONFIGURATION_ERROR,
                message="the SQ URL must look like http://host[:port][/path], with no query string or fragment",
            )
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout_seconds

    def put_scroll(
        self, phext: str, coordinate: str, text: str, mode: EnumScrollWriteMode
    ) -> ModelScrollWrite:
        bare_name = phext.removesuffix(".phext")
        query = urllib.parse.urlencode({"c": coordinate, "p": bare_name})
        url = f"{self._base_url}/api/v2/{_ENDPOINTS[mode]}?{query}"
        body = text.encode("utf-8")
        request = urllib.request.Request(url, data=body, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=self._timeout) as response:
                reply = response.read()
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                raise ModelOnexError(
                    error_code=EnumCoreErrorCode.NOT_FOUND,
                    message="the scroll sink holds no phext at this name",
                    phext=phext,
                    coordinate=coordinate,
                ) from exc
            raise ModelOnexError(
                error_code=EnumCoreErrorCode.OPERATION_FAILED,
                message="the scroll sink answered with an error",
                phext=phext,
                coordinate=coordinate,
                http_status=exc.code,
            ) from exc
        except (urllib.error.URLError, http.client.HTTPException, TimeoutError, OSError) as exc:
            raise ModelOnexError(
                error_code=EnumCoreErrorCode.NETWORK_ERROR,
                message="the scroll sink cannot be reached",
                phext=phext,
                coordinate=coordinate,
            ) from exc
        match = _BYTES_REPLY.match(reply.decode("utf-8", errors="replace").strip())
        if match is None or int(match.group(1)) != len(body):
            # SQ confirms a write by counting the bytes it took. A reply
            # that does not count exactly what was sent is not a receipt
            # this adapter will vouch for.
            raise ModelOnexError(
                error_code=EnumCoreErrorCode.OPERATION_FAILED,
                message="the scroll sink answered with something unusable",
                phext=phext,
                coordinate=coordinate,
            )
        return ModelScrollWrite(
            phext=phext,
            coordinate=coordinate,
            mode=mode,
            text=text,
            bytes_written=int(match.group(1)),
        )
