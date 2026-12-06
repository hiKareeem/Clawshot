"""The stable, read-only OBS link: its own loopback listener, separate from the app's token-authenticated server.

The listener serves only the OBS page (tracker.html/js/css and style.css), the explicitly projected tracker view
(``controller.obs_snapshot()``) and the tracker's own allowed local icons. It never reaches the app dispatcher,
its paths or its actions, and the app's rotating token is never accepted on it. Every change to the link
(port, reset, retry, temporary, appearance) arrives through the app's own authenticated API as ``ObsManager.call``.

Order of every durable change: bind first, persist second, advertise last. A failed bind or write leaves the working
link and obs.json exactly as they were, and no link is shown that this window does not actually serve."""

import errno
import hashlib
import json
import os
import secrets
import socket
import sys
import threading
import time
from contextlib import suppress
from copy import deepcopy
from functools import cache
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from clawshot.app import obs_preferences as stored
from clawshot.app.obs_words import WORDS, text

ASSETS = Path(__file__).with_name("static")
STATIC = {
    "tracker.html": ("tracker.html", "text/html"),
    "tracker.js": ("tracker.js", "text/javascript"),
    "tracker.css": ("tracker.css", "text/css"),
    "style.css": ("style.css", "text/css"),
}
TOKEN_HEADER = "X-Clawshot-OBS-Token"
REQUEST_SECONDS = 2  # the OBS page's requests are tiny; an idle connection never holds a close for long
PEER_CLOSE_SECONDS = 1
POLL_SECONDS = 0.1
ADDRESS_IN_USE = frozenset({errno.EADDRINUSE, getattr(errno, "WSAEADDRINUSE", errno.EADDRINUSE)})
SECURITY_HEADERS = (
    ("Cache-Control", "no-store"),
    ("X-Content-Type-Options", "nosniff"),
    ("Referrer-Policy", "no-referrer"),
    ("Cross-Origin-Resource-Policy", "same-origin"),
    (
        "Content-Security-Policy",
        "default-src 'none'; script-src 'self'; style-src 'self'; "
        "connect-src 'self'; img-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'",
    ),
)


@cache
def view_revision() -> str:
    """A digest of the OBS page's own assets: a loaded page that sees it change reloads the same URL."""
    digest = hashlib.sha256()
    for route in sorted(STATIC):
        content = (ASSETS / STATIC[route][0]).read_bytes()
        digest.update(f"{route}\0{len(content)}\0".encode())
        digest.update(content)
    return digest.hexdigest()[:16]


def disabled_snapshot() -> dict:
    """Embedded and test servers: the OBS link is an explicit capability they did not opt into."""
    return {
        "enabled": False,
        "serving": False,
        "temporary": False,
        "owner": False,
        "can_apply": False,
        "can_reset": False,
        "url": "",
        "port": stored.DEFAULT_PORT,
        "layout": deepcopy(stored.DEFAULT_LAYOUT),
        "message": "",
        "words": dict(WORDS),
    }


class Listener(ThreadingHTTPServer):
    """One exclusive 127.0.0.1 port answering only for ``token``; ``token`` may be switched atomically (reset)."""

    daemon_threads = True
    block_on_close = False  # close() joins the request threads itself, with a bound

    def __init__(self, port: int, token: str, controller):
        self.token = token
        self.controller = controller
        self.thread = None
        self.handlers = []
        super().__init__(("127.0.0.1", port), Handler)
        self.authority = f"127.0.0.1:{self.server_port}"
        self.origin = "http://" + self.authority

    @property
    def url(self) -> str:
        return f"{self.origin}/o/{self.token}/tracker.html"

    def server_bind(self):
        """Never share the port with, or let it be taken over by, another live listener."""
        if os.name == "nt":
            # Without this, Windows lets a later SO_REUSEADDR socket bind this port and receive its connections.
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        elif sys.platform.startswith("linux"):
            # Linux refuses this bind while any other socket listens here; this only skips TIME_WAIT leftovers.
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.socket.bind(self.server_address)
        self.server_address = self.socket.getsockname()
        self.server_name, self.server_port = self.server_address[:2]

    def process_request(self, request, client_address):
        # Only serve_forever's thread appends; close() reads the list after that loop has stopped.
        thread = threading.Thread(target=self.process_request_thread, args=(request, client_address), daemon=True)
        self.handlers = [handler for handler in self.handlers if handler.is_alive()] + [thread]
        thread.start()

    def shutdown_request(self, request):
        """Close passively: every reply has a Content-Length, so the client closes first and no connection of ours
        stays active on this port, which would refuse the next exclusive bind of a quick restart."""
        with suppress(OSError):  # the peer already left, or the bounded wait expired
            deadline = time.monotonic() + PEER_CLOSE_SECONDS
            while (left := deadline - time.monotonic()) > 0:
                request.settimeout(left)
                if not request.recv(4096):
                    break
            request.shutdown(socket.SHUT_WR)
        self.close_request(request)

    def handle_error(self, request, client_address):
        pass  # no tracebacks, request lines (token paths) or controller text in any log

    def serve(self) -> None:
        self.thread = threading.Thread(target=self.serve_forever, args=(POLL_SECONDS,), daemon=True, name="OBS link")
        self.thread.start()

    def close(self) -> None:
        if self.thread is not None:
            self.shutdown()
            self.thread.join()
        self.server_close()
        deadline = time.monotonic() + REQUEST_SECONDS + PEER_CLOSE_SECONDS + 1
        for handler in self.handlers:
            handler.join(max(0.0, deadline - time.monotonic()))


class Handler(BaseHTTPRequestHandler):
    server_version = "Clawshot"
    sys_version = ""

    def setup(self):
        super().setup()
        self.connection.settimeout(REQUEST_SECONDS)

    def log_message(self, *_):
        pass  # no token paths in access logs

    def send_error(self, code, message=None, explain=None):
        """Malformed and unsupported requests: a bare status, never echoing the request line (it holds the token)."""
        self.deny(code)

    def reply(self, status, raw: bytes, content_type: str, *headers) -> None:
        try:
            self.send_response(status)
            charset = "" if content_type == "image/png" else "; charset=utf-8"
            self.send_header("Content-Type", content_type + charset)
            self.send_header("Content-Length", str(len(raw)))
            for name, value in SECURITY_HEADERS + headers:
                self.send_header(name, value)
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(raw)
        except ConnectionError:
            self.close_connection = True  # a departed client cannot receive anything either

    def deny(self, status, *headers) -> None:
        self.close_connection = True
        body = json.dumps({"error": HTTPStatus(status).phrase}).encode()
        self.reply(status, body, "application/json", *headers)

    def refuse(self):
        self.deny(405, ("Allow", "GET"))

    do_HEAD = do_POST = do_PUT = do_DELETE = do_PATCH = do_OPTIONS = do_TRACE = do_CONNECT = refuse

    def do_GET(self):
        server = self.server
        token = server.token  # read once: a reset switches it between requests, never within one
        supplied, slash, route = self.path.removeprefix("/o/").partition("/")
        if (
            self.headers.get("Host") != server.authority
            or self.headers.get("Origin", server.origin) != server.origin
            or self.headers.get("Sec-Fetch-Site") == "cross-site"
            or not self.path.startswith("/o/")
            or not slash
            or not supplied.isascii()
            or not secrets.compare_digest(supplied, token)
        ):
            self.deny(403)
            return
        if route in STATIC:
            filename, content_type = STATIC[route]
            self.reply(200, (ASSETS / filename).read_bytes(), content_type)
            return
        if route.startswith("tracker-icons/"):
            actor = route.removeprefix("tracker-icons/").removesuffix(".png")
            if not route.endswith(".png") or not actor.isascii() or not actor.replace("_", "").isalnum():
                self.deny(404)
                return
            try:
                image = server.controller.icon(actor)
            except (OSError, ValueError, ImportError):
                image = None
            if image is None:
                self.deny(404)
            else:
                self.reply(200, image, "image/png")
            return
        if route != "api/tracker-obs":
            self.deny(404)
            return
        header = self.headers.get(TOKEN_HEADER, "")
        if not header.isascii() or not secrets.compare_digest(header, token):
            self.deny(403)
            return
        try:
            view = server.controller.obs_snapshot() | {"view_revision": view_revision()}
            raw = json.dumps(view, ensure_ascii=False).encode("utf-8")
        except (OSError, ValueError, TypeError, ImportError):
            self.deny(500)
            return
        self.reply(200, raw, "application/json")


class ObsManager:
    """The OBS link of one app window. ``path`` is obs.json beside the preferences, or None for memory only
    (no file, no ownership lock). Construction starts nothing; ``start`` and every action report problems in
    the snapshot's message rather than raising, except validation of the request itself (ValueError)."""

    def __init__(self, controller, path: Path | None):
        self.controller = controller
        self.preferences = stored.ObsPreferences(path)
        self.lock = threading.RLock()
        self.owner = None  # the OwnerLock while this window manages the profile's stable link
        self.stable = None  # serving the saved port and token
        self.temporary = None  # an explicit per-run port and token; never alongside the stable listener
        self.layout = deepcopy(stored.DEFAULT_LAYOUT)
        self.message = ""
        self.closed = False

    def start(self) -> dict:
        with self.lock:
            if not self.closed and self.stable is None:
                self.message = self._stabilize()
            return self.snapshot()

    def snapshot(self) -> dict:
        with self.lock:
            listener = self.stable if self.stable is not None else self.temporary
            owner = self._owns()
            return {
                "enabled": True,
                "serving": listener is not None,
                "temporary": self.temporary is not None,
                "owner": owner,
                "can_apply": owner and self.preferences.status != stored.UNREADABLE,
                "can_reset": owner,
                "url": listener.url if listener is not None else "",
                "port": self.preferences.port,
                "layout": deepcopy(self.layout),
                "message": self.message,
                "words": dict(WORDS),
            }

    def call(self, method: str, route: str, body: dict) -> dict:
        """The app's authenticated OBS routes; the app has already checked its own token, Host and Origin."""
        if method == "GET" and route == "obs":
            return self.snapshot()
        if method == "POST" and route == "obs-port":
            return self.set_port(body.get("port"))
        if method == "POST" and route == "obs-reset":
            return self.reset(body.get("confirmed"), body.get("port"))
        if method == "POST" and route == "obs-retry":
            return self.retry()
        if method == "POST" and route == "obs-temporary":
            return self.use_temporary()
        if method == "POST" and route == "obs-layout":
            return self.set_layout(body.get("layout"))
        raise LookupError("Unknown endpoint")

    def retry(self) -> dict:
        with self.lock:
            if not self.closed:
                self.message = self._stabilize() if self.stable is None else text("ready")
            return self.snapshot()

    def use_temporary(self) -> dict:
        """A fresh per-run read-only token on a random port; changes no saved port or token. Needs no ownership."""
        with self.lock:
            if self.closed or self.stable is not None:
                return self.snapshot()  # the stable link already serves; nothing to fall back from
            if self.temporary is None:
                try:
                    listener = Listener(0, stored.new_token(), self.controller)
                except OSError:
                    self.message = text("temporary_error")
                    return self.snapshot()
                listener.serve()
                self.temporary = listener
            self.message = text("temporary")
            return self.snapshot()

    def set_port(self, value) -> dict:
        port = stored.valid_port(value)
        with self.lock:
            refused = self._refusal(repair=False)
            if refused:
                self.message = refused
            elif self.preferences.status == stored.READY and port == self.preferences.port:
                self.message = self._stabilize() if self.stable is None else text("ready")
            else:
                token = self.preferences.token if self.preferences.status == stored.READY else stored.new_token()
                self.message = self._serve(port, token, success="port_saved")
            return self.snapshot()

    def reset(self, confirmed, value) -> dict:
        """A replacement OBS-only token (the old URL stops working) on ``port``; also repairs unreadable preferences."""
        if confirmed is not True:
            raise ValueError(text("reset_confirmation"))
        port = stored.valid_port(value)
        with self.lock:
            refused = self._refusal(repair=True)
            if refused:
                self.message = refused
                return self.snapshot()
            token = stored.new_token()
            if self.stable is None or self.stable.server_port != port:
                self.message = self._serve(port, token, success="reset_saved", switch_back=False)
                return self.snapshot()
            try:  # keep serving this port: persist the replacement, then switch the accepted token
                self.preferences.save(port, token, self.layout)
            except OSError:
                self.message = text("write_error")
            else:
                self.stable.token = token
                self.message = text("reset_saved")
            return self.snapshot()

    def set_layout(self, value) -> dict:
        """Saved with the link while this window owns readable preferences; otherwise for this window only."""
        layout = stored.valid_layout(value)
        with self.lock:
            if self._owns() and self.preferences.status == stored.READY:
                if layout != self.layout:
                    try:
                        self.preferences.save(self.preferences.port, self.preferences.token, layout)
                    except OSError:
                        self.message = text("write_error")
                        return self.snapshot()
                if self.message == text("write_error"):  # the latest change succeeded: no stale failure
                    self.message = self._steady()
            self.layout = layout
            return self.snapshot()

    def close(self) -> None:
        with self.lock:
            self.closed = True
            listeners, self.stable, self.temporary = (self.stable, self.temporary), None, None
            for listener in listeners:
                if listener is not None:
                    listener.close()
            if self.owner is not None:
                self.owner.release()
                self.owner = None

    def _owns(self) -> bool:
        return not self.closed and (self.preferences.path is None or self.owner is not None)

    def _refusal(self, *, repair: bool) -> str:
        """Why this window may not change the saved link, or "" when it may."""
        if not self._owns():
            return text("other_owner")
        if not repair and self.preferences.status == stored.UNREADABLE:
            return text("read_error")
        return ""

    def _steady(self) -> str:
        return text("ready") if self.stable is not None else text("temporary") if self.temporary is not None else ""

    def _claim(self) -> str:
        """The reason this window does not own the profile's stable link, or "" once it does."""
        if self._owns():
            return ""
        try:
            self.owner = stored.OwnerLock.acquire(self.preferences.owner_path)
        except OSError:
            return text("write_error")
        if self.owner is None:
            self.preferences.load()  # read only, to show the owner's port; its token is never served here
            return text("other_owner")
        return ""

    def _stabilize(self) -> str:
        """Own and serve the saved link, or create it on first use: bind, then persist, then advertise."""
        refused = self._claim()
        if refused:
            return refused
        self.preferences.load()
        if self.preferences.status == stored.UNREADABLE:
            return text("read_error")
        if self.preferences.status == stored.READY:
            self.layout = deepcopy(self.preferences.layout)
            return self._serve(self.preferences.port, self.preferences.token, success="ready", persist=False)
        return self._serve(self.preferences.port, stored.new_token(), success="ready")

    def _serve(self, port: int, token: str, *, success: str, persist: bool = True, switch_back: bool = True) -> str:
        """Replace the advertised link by a stable one on ``port``; any failure keeps every link and file as it was."""
        working = self.stable is not None or self.temporary is not None
        try:
            listener = Listener(port, token, self.controller)
        except OSError as error:
            key = "port_busy" if error.errno in ADDRESS_IN_USE else "bind_error"
            return text(key + "_working" if working else key, port=port)
        if persist:
            try:
                self.preferences.save(port, token, self.layout)
            except OSError:
                listener.server_close()
                return text("write_error")
        listener.serve()
        replaced = self.temporary is not None
        old = (self.stable, self.temporary)
        self.stable, self.temporary = listener, None
        for previous in old:
            if previous is not None:
                previous.close()
        return text("stable_after_temporary") if replaced and switch_back else text(success)
