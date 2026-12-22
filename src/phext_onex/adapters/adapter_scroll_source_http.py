import http.client
import urllib.error
import urllib.parse
import urllib.request

from omnibase_core.enums.enum_core_error_code import EnumCoreErrorCode
from omnibase_core.errors.model_onex_error import ModelOnexError
from pydantic import ValidationError

from phext_onex.models.model_scroll import ModelScroll

__all__ = ["AdapterScrollSourceHttp"]


def _is_http_address(base_url: str) -> bool:
    """True for http://host[:port][/path] or the https form, with no query string or fragment."""
    try:
        address = urllib.parse.urlsplit(base_url)
        has_host = (
            address.scheme in ("http", "https")
            and bool(address.hostname)
            and address.port != 0
        )
    except ValueError:
        # An unclosed IPv6 bracket, or a port that is not a number in range.
        return False
    # The API path is added after the base, so a query string or fragment would swallow it.
    return has_host and "?" not in base_url and "#" not in base_url


class AdapterScrollSourceHttp:
    """Read scrolls from an SQ server over its REST API.

    GET <base_url>/api/v2/select?c=<coordinate>&p=<phext name>

    Verified against live SQ v0.6.0 on 2026-12-21 (see VALIDATION.md):

    - ``p`` is the phext's bare name: SQ appends ``.phext`` itself, so
      ``p=emise.phext`` looks for ``emise.phext.phext`` and fails. This
      adapter strips a trailing ``.phext`` from the name it is given.
    - A hit returns 200 with the scroll text as the raw body. Nothing in
      the response echoes the phext or coordinate back, so this adapter
      fills those fields from the request, which means the handler's
      wrong-coordinate check cannot catch a mis-routed SQ reply through
      this adapter.
    - A miss — no scroll at the coordinate — returns **200 with an empty
      body**, not 404. Empty therefore means NOT_FOUND here. A genuinely
      empty scroll is indistinguishable from a missing one; that is SQ's
      ambiguity, not something an adapter can resolve.
    - An unknown phext name returns 503 with a plain-text SegmentFault
      message, which this adapter reports as OPERATION_FAILED.
    """

    def __init__(self, base_url: str, timeout_seconds: float = 5.0) -> None:
        if not _is_http_address(base_url):
            # Caught here, a mistyped address is a setup error. Left alone, urllib
            # raises a bare ValueError. The address is not repeated in the error,
            # because an address can carry a credential.
            raise ModelOnexError(
                error_code=EnumCoreErrorCode.CONFIGURATION_ERROR,
                message="the SQ URL must look like http://host[:port][/path], with no query string or fragment",
            )
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout_seconds

    def get_scroll(self, phext: str, coordinate: str) -> ModelScroll:
        bare_name = phext.removesuffix(".phext")
        query = urllib.parse.urlencode({"c": coordinate, "p": bare_name})
        url = f"{self._base_url}/api/v2/select?{query}"
        try:
            with urllib.request.urlopen(url, timeout=self._timeout) as response:
                body = response.read()
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                raise ModelOnexError(
                    error_code=EnumCoreErrorCode.NOT_FOUND,
                    message="the scroll source holds no scroll at this coordinate",
                    phext=phext,
                    coordinate=coordinate,
                ) from exc
            raise ModelOnexError(
                error_code=EnumCoreErrorCode.OPERATION_FAILED,
                message="the scroll source answered with an error",
                phext=phext,
                coordinate=coordinate,
                http_status=exc.code,
            ) from exc
        except (urllib.error.URLError, http.client.HTTPException, TimeoutError, OSError) as exc:
            raise ModelOnexError(
                error_code=EnumCoreErrorCode.NETWORK_ERROR,
                message="the scroll source cannot be reached",
                phext=phext,
                coordinate=coordinate,
            ) from exc
        if not body:
            # SQ answers a missing coordinate with 200 and an empty body.
            raise ModelOnexError(
                error_code=EnumCoreErrorCode.NOT_FOUND,
                message="the scroll source holds no scroll at this coordinate",
                phext=phext,
                coordinate=coordinate,
            )
        try:
            text = body.decode("utf-8")
            return ModelScroll(phext=phext, coordinate=coordinate, text=text)
        except (UnicodeDecodeError, ValidationError) as exc:
            raise ModelOnexError(
                error_code=EnumCoreErrorCode.OPERATION_FAILED,
                message="the scroll source answered with something unusable",
                phext=phext,
                coordinate=coordinate,
            ) from exc
