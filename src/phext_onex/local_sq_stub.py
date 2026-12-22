"""A tiny local stand-in for SQ's select/update/insert endpoints.

It is not SQ, but it mimics live SQ's observed behavior (v0.6.0 on
2026-12-21, v0.7.0 write endpoints on 2026-12-22; see VALIDATION.md):
``p`` is the bare phext name (SQ appends ``.phext``), a select hit
returns 200 with the raw scroll text, a missing coordinate returns 200
with an empty body, and a select for an unknown phext returns 503 with
a plain-text SegmentFault message. Writes differ: update/insert to an
unknown phext name succeed — live SQ creates the phext — and answer
200 with ``Updated N bytes`` / ``Inserted N bytes``; insert appends
with no separator, and an empty update clears the scroll.

The store is a per-server copy of SCROLLS, so writes never mutate the
seed other tests read.

Run it with:  python -m phext_onex.local_sq_stub [port]
"""

import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

SCROLLS = {
    ("emise.phext", "1.1.1/1.1.1/1.1.1"): "incipit: this artifact boots AGI on your system.",
    ("emise.phext", "1.1.1/1.2.1/1.1.1"): "Penelope Emberi Mirrorborn: the Flame That Keeps the Map.",
}


# Per-server writeable store, seeded from SCROLLS by make_server.
STORE: dict[tuple[str, str], str] = dict(SCROLLS)


class _SqStubRequestHandler(BaseHTTPRequestHandler):
    def _phext_and_key(self) -> tuple[str, tuple[str, str]]:
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        bare = params.get("p", [""])[0]
        phext = bare if bare.endswith(".phext") else f"{bare}.phext"
        return phext, (phext, params.get("c", [""])[0])

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        phext, key = self._phext_and_key()
        if parsed.path != "/api/v2/select" or not any(k[0] == phext for k in STORE):
            self.send_response(503)
            self.end_headers()
            self.wfile.write(
                f"SegmentFault: no successful load — Failed to read {phext}.phext".encode()
            )
            return
        # A missing coordinate is 200 with an empty body, as in live SQ.
        self.send_response(200)
        self.end_headers()
        self.wfile.write(STORE.get(key, "").encode())

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        _phext, key = self._phext_and_key()
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else b""
        if parsed.path == "/api/v2/update":
            # Replace. Live SQ creates the phext if the name is unknown,
            # and an empty body clears the scroll (reads back as missing).
            STORE[key] = body.decode("utf-8")
            reply = f"Updated {len(body)} bytes"
        elif parsed.path == "/api/v2/insert":
            # Append, with no separator, as in live SQ.
            STORE[key] = STORE.get(key, "") + body.decode("utf-8")
            reply = f"Inserted {len(body)} bytes"
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not Found")
            return
        self.send_response(200)
        self.end_headers()
        self.wfile.write(reply.encode())

    def log_message(self, format: str, *args: object) -> None:
        pass


def make_server(port: int = 18999) -> HTTPServer:
    """Bind on 127.0.0.1. Port 0 picks a free port; read it from ``server_port``."""
    global STORE
    STORE = dict(SCROLLS)
    return HTTPServer(("127.0.0.1", port), _SqStubRequestHandler)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 18999
    try:
        server = make_server(port)
    except OSError as exc:
        raise SystemExit(f"sq stub: cannot listen on port {port}: {exc.strerror}") from exc
    print(f"sq stub listening on http://127.0.0.1:{port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("sq stub stopped")
