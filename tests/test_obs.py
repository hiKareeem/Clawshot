"""The stable, read-only OBS link through its own loopback listener, with invented tracker state only.

obs.json creation, reuse, preservation and atomic failure; the profile's OS-held ownership across windows and
processes; explicit temporary links; port changes; confirmed resets; the read-only listener's authorization matrix;
and a quick same-port restart while OBS polls. No app window, game, browser, seed or real preferences."""

import base64
import errno
import http.client
import json
import os
import socket
import subprocess
import sys
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from clawshot.app import obs_preferences
from clawshot.app.obs_preferences import DEFAULT_LAYOUT, TRACKER_SECTIONS, OwnerLock, valid_token
from clawshot.app.obs_words import WORDS, text
from clawshot.app.paths import SOURCE_ROOT
from clawshot.ui import obs
from clawshot.ui.obs import ObsManager, disabled_snapshot

APP_DEFAULT_PORT = obs_preferences.DEFAULT_PORT  # before socket-using tests substitute a private free port
STATIC = Path(obs.__file__).with_name("static")
PNG = b"\x89PNG\r\n\x1a\nsynthetic icon"
FIXED_TOKEN = base64.urlsafe_b64encode(bytes(range(32))).decode("ascii").rstrip("=")
WINDOWLESS = (subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS) if os.name == "nt" else 0


class Tracker:
    """Only the two reads the OBS listener may make. Reaching anything else (configure, mark, the unprojected
    snapshot, ...) is recorded and fails the request."""

    def __init__(self, seed=73):
        self.view = {"seed": seed, "state": {"items": [{"name": "Bow", "icon": "Item_Bow"}]}}
        self.images = {"Item_Bow": PNG}
        self.reads = []
        self.forbidden = []
        self.failure = None

    def obs_snapshot(self):
        self.reads.append("view")
        if self.failure is not None:
            raise self.failure
        return json.loads(json.dumps(self.view))

    def icon(self, actor):
        self.reads.append(actor)
        image = self.images.get(actor)
        if isinstance(image, Exception):
            raise image
        return image

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        self.forbidden.append(name)
        raise AssertionError(f"the OBS listener reached the tracker's {name}")


@pytest.fixture(autouse=True)
def private_default_port(monkeypatch):
    """No test claims the real proposed port: the player's own Clawshot may be serving it."""
    port = free_port()
    monkeypatch.setattr(obs_preferences, "DEFAULT_PORT", port)
    return port


@pytest.fixture
def make():
    managers = []

    def create(path, tracker=None):
        manager = ObsManager(tracker if tracker is not None else Tracker(), path)
        managers.append(manager)
        return manager

    yield create
    for manager in managers:
        manager.close()


@pytest.fixture
def profile(tmp_path):
    return tmp_path / "profile" / "obs.json"


@pytest.fixture
def served(profile, make):
    tracker = Tracker()
    return tracker, make(profile, tracker).start()["url"]


@pytest.fixture
def assets(tmp_path, monkeypatch):
    """A private copy of the OBS page's assets, as an installed update would replace them."""
    folder = tmp_path / "static"
    folder.mkdir()
    for name in obs.STATIC:
        (folder / name).write_bytes((STATIC / name).read_bytes())
    monkeypatch.setattr(obs, "ASSETS", folder)
    obs.view_revision.cache_clear()
    yield folder
    obs.view_revision.cache_clear()


def free_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


@contextmanager
def occupied(port):
    """Another program's ordinary listener."""
    with socket.socket() as other:
        other.bind(("127.0.0.1", port))
        other.listen()
        yield


def is_free(port, seconds=2):
    """Nobody listens on the port any more (allowing the instant a just-closed connection takes to finish)."""
    deadline = time.monotonic() + seconds
    while True:
        with socket.socket() as probe:
            if os.name == "nt":
                probe.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            elif sys.platform.startswith("linux"):
                probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                probe.bind(("127.0.0.1", port))
                return True
            except OSError:
                if time.monotonic() >= deadline:
                    return False
        time.sleep(0.05)


def require_serving(snapshot):
    """A real startup attempt must succeed; retrying here would hide a restart broken for the player."""
    assert snapshot["serving"], snapshot
    return snapshot


def prefix(url):
    return urlsplit(url).path.removesuffix("tracker.html")


def token_of(url):
    return prefix(url).split("/")[2]


def send(url, route="tracker.html", *, method="GET", headers=None, body=None, path=None, obs_token=None):
    """One request as OBS (or anything else on this computer) makes it; the OBS header only with ``obs_token``."""
    outgoing = {} if obs_token is None else {"X-Clawshot-OBS-Token": obs_token}
    outgoing.update(headers or {})
    connection = http.client.HTTPConnection("127.0.0.1", urlsplit(url).port, timeout=10)
    try:
        connection.request(method, path or prefix(url) + route, body=body, headers=outgoing)
        response = connection.getresponse()
        content = response.read()
        return response.status, {name.lower(): value for name, value in response.getheaders()}, content
    finally:
        connection.close()


def view(url, *, headers=None):
    return send(url, "api/tracker-obs", headers=headers, obs_token=token_of(url))


def read_view(url):
    status, _, content = view(url)
    assert status == 200, content
    return json.loads(content)


def exchange(port, request: bytes) -> bytes:
    """A raw request; everything the listener sends back until it closes."""
    with socket.create_connection(("127.0.0.1", port), timeout=10) as connection:
        connection.sendall(request)
        connection.shutdown(socket.SHUT_WR)
        reply = b""
        while chunk := connection.recv(65536):
            reply += chunk
    return reply


def status_of(reply: bytes):
    return int(reply.split(b" ", 2)[1]) if reply.startswith(b"HTTP/") else None


def assert_private(headers):
    assert headers["cache-control"] == "no-store" and headers["referrer-policy"] == "no-referrer"
    assert headers["x-content-type-options"] == "nosniff"
    assert headers["cross-origin-resource-policy"] == "same-origin"
    policy = headers["content-security-policy"]
    assert "default-src 'none'" in policy and "frame-ancestors 'none'" in policy and "connect-src 'self'" in policy
    assert not any(name.startswith("access-control-") for name in headers)


def stored(path):
    return json.loads(path.read_text(encoding="utf-8"))


def config_bytes(**changes):
    data = {"format": 1, "port": 30000, "token": FIXED_TOKEN, "layout": DEFAULT_LAYOUT} | changes
    return json.dumps(data).encode()


def fail_replace(*args):
    raise OSError("synthetic replace failure")


class Poller:
    """OBS polling the view every few milliseconds, across a restart."""

    def __init__(self, url):
        self.url = url
        self.seeds = []
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self.run, daemon=True)

    def run(self):
        while not self.stop.is_set():
            try:
                status, _, content = view(self.url)
                self.seeds.append(json.loads(content)["seed"] if status == 200 else status)
            except (OSError, ValueError, http.client.HTTPException):
                self.seeds.append(None)  # the app is closed or restarting
            self.stop.wait(0.01)

    def wait_for(self, seed, seconds=15):
        deadline = time.monotonic() + seconds
        while seed not in self.seeds:
            assert time.monotonic() < deadline, self.seeds[-20:]
            time.sleep(0.01)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *_):
        self.stop.set()
        self.thread.join(20)


def test_new_profile_shows_the_approved_port_without_claiming_it(profile, make, monkeypatch):
    monkeypatch.setattr(obs_preferences, "DEFAULT_PORT", APP_DEFAULT_PORT)

    def no_socket(*args, **kwargs):
        pytest.fail("Reading the initial OBS preference must not bind any port")

    monkeypatch.setattr(socket, "socket", no_socket)
    manager = make(profile)
    snapshot = manager.snapshot()
    assert snapshot["port"] == 27345
    assert snapshot["url"] == "" and not profile.parent.exists()


def test_disabled_capability_is_explicit_and_returns_copies():
    snapshot = disabled_snapshot()
    assert snapshot == {
        "enabled": False,
        "serving": False,
        "temporary": False,
        "owner": False,
        "can_apply": False,
        "can_reset": False,
        "url": "",
        "port": obs_preferences.DEFAULT_PORT,
        "layout": DEFAULT_LAYOUT,
        "message": "",
        "words": WORDS,
    }
    snapshot["layout"]["sections"].append("areas")
    snapshot["words"]["ready"] = "changed"
    assert disabled_snapshot()["layout"]["sections"] == ["dungeons", "collection", "items", "rewards"]
    assert disabled_snapshot()["words"]["ready"] == "OBS link ready."


def test_first_launch_binds_then_saves_then_advertises(profile, make, monkeypatch, private_default_port):
    manager = make(profile)
    assert not profile.parent.exists()  # constructing starts and writes nothing
    original = obs_preferences.write
    seen = []

    def spy(path, data):
        seen.append((is_free(data["port"], seconds=0), manager.snapshot()["url"], data))
        original(path, data)

    monkeypatch.setattr(obs_preferences, "write", spy)
    snapshot = manager.start()
    [(free, advertised, data)] = seen
    assert not free and advertised == ""  # bound first, saved second, advertised last
    token = data["token"]
    assert snapshot == {
        "enabled": True,
        "serving": True,
        "temporary": False,
        "owner": True,
        "can_apply": True,
        "can_reset": True,
        "url": f"http://127.0.0.1:{private_default_port}/o/{token}/tracker.html",
        "port": private_default_port,
        "layout": DEFAULT_LAYOUT,
        "message": text("ready"),
        "words": WORDS,
    }
    assert valid_token(token) and len(base64.urlsafe_b64decode(token + "=")) == 32
    assert stored(profile) == {"format": 1, "port": private_default_port, "token": token, "layout": DEFAULT_LAYOUT}
    assert sorted(path.name for path in profile.parent.iterdir()) == ["obs.json", "obs.lock"]
    status, _, page = send(snapshot["url"])
    assert status == 200 and page == (STATIC / "tracker.html").read_bytes()


def test_restart_and_update_reuse_the_exact_url_and_appearance(profile, make, assets):
    first = make(profile, Tracker(seed=1))
    url = first.start()["url"]
    layout = DEFAULT_LAYOUT | {"transparent": True, "columns": "5", "names": "full", "sections": ["items", "songs"]}
    assert first.call("POST", "obs-layout", {"layout": layout})["layout"] == layout
    revision = read_view(url)["view_revision"]
    first.close()
    before = profile.read_bytes(), profile.stat().st_mtime_ns

    (assets / "tracker.js").write_bytes(b"// a later Clawshot's renderer\n")  # the update
    obs.view_revision.cache_clear()  # a new process
    second = make(profile, Tracker(seed=2))
    snapshot = require_serving(second.start())
    assert snapshot["url"] == url and snapshot["layout"] == layout and snapshot["message"] == text("ready")
    assert (profile.read_bytes(), profile.stat().st_mtime_ns) == before  # a normal restart writes nothing
    data = read_view(url)
    assert data["seed"] == 2 and data["view_revision"] != revision  # same URL; the page reloads its new assets
    assert send(url, "tracker.js")[2] == b"// a later Clawshot's renderer\n"


def test_busy_preferred_port_saves_nothing_until_a_retry_succeeds(profile, make, private_default_port):
    manager = make(profile)
    with occupied(private_default_port):
        snapshot = manager.start()
        assert (snapshot["serving"], snapshot["url"], snapshot["owner"]) == (False, "", True)
        assert snapshot["message"] == text("port_busy", port=private_default_port)
        assert snapshot["can_apply"] and snapshot["can_reset"]
        assert not profile.exists()
        temporary = manager.call("POST", "obs-temporary", {})
        url = temporary["url"]
        assert temporary["serving"] and temporary["temporary"] and temporary["message"] == text("temporary")
        assert urlsplit(url).port != private_default_port and temporary["port"] == private_default_port
        assert read_view(url)["seed"] == 73
        assert manager.call("POST", "obs-temporary", {})["url"] == url
        retried = manager.call("POST", "obs-retry", {})
        assert retried["message"] == text("port_busy_working", port=private_default_port)
        assert retried["url"] == url and retried["temporary"]
        layout = DEFAULT_LAYOUT | {"labels": True}
        assert manager.call("POST", "obs-layout", {"layout": layout})["layout"] == layout
        assert not profile.exists()  # no durable link yet: the appearance waits in memory
    stable = manager.call("POST", "obs-retry", {})
    assert stable["message"] == text("stable_after_temporary") and not stable["temporary"]
    assert urlsplit(stable["url"]).port == private_default_port and token_of(stable["url"]) != token_of(url)
    assert stored(profile) == {
        "format": 1,
        "port": private_default_port,
        "token": token_of(stable["url"]),
        "layout": layout,
    }
    assert is_free(urlsplit(url).port)  # switching back closed the temporary link


def test_failed_first_save_advertises_nothing_and_frees_the_port(profile, make, monkeypatch, private_default_port):
    manager = make(profile)
    with monkeypatch.context() as patch:
        patch.setattr(Path, "replace", fail_replace)
        snapshot = manager.start()
    assert (snapshot["serving"], snapshot["url"], snapshot["message"]) == (False, "", text("write_error"))
    assert sorted(path.name for path in profile.parent.iterdir()) == ["obs.lock"]  # no file, no staged leftover
    assert is_free(private_default_port, seconds=0)
    retried = manager.call("POST", "obs-retry", {})
    assert retried["message"] == text("ready") and stored(profile)["token"] == token_of(retried["url"])


UNREADABLE = {
    "not json": b"{not json",
    "empty": b"",
    "not utf-8": b"\xff\xfe{}",
    "list": b"[]",
    "future format": config_bytes(format=2),
    "unknown key": config_bytes(seed=73),
    "missing layout": json.dumps({"format": 1, "port": 30000, "token": FIXED_TOKEN}).encode(),
    "short token": config_bytes(token="abc"),
    "padded token": config_bytes(token=FIXED_TOKEN + "="),
    "non-canonical token": config_bytes(token="A" * 42 + "B"),
    "privileged port": config_bytes(port=80),
    "text port": config_bytes(port="30000"),
    "float port": config_bytes(port=30000.0),
    "boolean port": config_bytes(port=True),
    "unknown section": config_bytes(layout=DEFAULT_LAYOUT | {"sections": ["items", "spoilers"]}),
    "coerced flag": config_bytes(layout=DEFAULT_LAYOUT | {"labels": 1}),
}


@pytest.mark.parametrize("raw", UNREADABLE.values(), ids=list(UNREADABLE))
def test_unreadable_preferences_are_kept_until_a_confirmed_reset(profile, make, raw, private_default_port):
    profile.parent.mkdir(parents=True)
    profile.write_bytes(raw)
    manager = make(profile)
    snapshot = manager.start()
    assert (snapshot["serving"], snapshot["url"], snapshot["message"]) == (False, "", text("read_error"))
    assert (snapshot["owner"], snapshot["can_apply"], snapshot["can_reset"]) == (True, False, True)
    assert snapshot["port"] == private_default_port and snapshot["layout"] == DEFAULT_LAYOUT
    port = free_port()
    assert manager.call("POST", "obs-port", {"port": port})["message"] == text("read_error")
    assert manager.call("POST", "obs-retry", {})["message"] == text("read_error")
    layout = DEFAULT_LAYOUT | {"icons": False}
    assert manager.call("POST", "obs-layout", {"layout": layout})["layout"] == layout
    assert profile.read_bytes() == raw and is_free(port, seconds=0)

    reset = manager.call("POST", "obs-reset", {"confirmed": True, "port": port})
    assert reset["message"] == text("reset_saved") and reset["serving"] and reset["can_apply"]
    assert stored(profile) == {"format": 1, "port": port, "token": token_of(reset["url"]), "layout": layout}
    assert token_of(reset["url"]) != FIXED_TOKEN and read_view(reset["url"])["seed"] == 73


def test_preferences_path_that_cannot_be_read_or_replaced_is_left_alone(profile, make):
    profile.mkdir(parents=True)
    manager = make(profile)
    assert manager.start()["message"] == text("read_error")
    port = free_port()
    reset = manager.call("POST", "obs-reset", {"confirmed": True, "port": port})
    assert (reset["message"], reset["serving"], reset["url"]) == (text("write_error"), False, "")
    assert profile.is_dir() and not any(profile.iterdir()) and is_free(port, seconds=0)
    assert sorted(path.name for path in profile.parent.iterdir()) == ["obs.json", "obs.lock"]


@pytest.mark.parametrize(
    "body", [{}, {"confirmed": False}, {"confirmed": "true"}, {"confirmed": 1}, {"confirmed": None}]
)
def test_reset_without_explicit_confirmation_changes_nothing(profile, make, body):
    manager = make(profile)
    before = manager.start()
    saved = profile.read_bytes()
    with pytest.raises(ValueError) as error:
        manager.call("POST", "obs-reset", body | {"port": before["port"]})
    assert str(error.value) == text("reset_confirmation")
    with pytest.raises(ValueError) as error:
        manager.call("POST", "obs-reset", {"confirmed": True, "port": 80})
    assert str(error.value) == text("invalid_port")
    assert manager.snapshot() == before and profile.read_bytes() == saved
    assert read_view(before["url"])["seed"] == 73


def test_reset_replaces_the_token_and_the_old_url_stops_working(profile, make):
    manager = make(profile)
    old = manager.start()
    layout = DEFAULT_LAYOUT | {"names": "none"}
    manager.call("POST", "obs-layout", {"layout": layout})
    reset = manager.call("POST", "obs-reset", {"confirmed": True, "port": old["port"]})
    assert reset["message"] == text("reset_saved") and reset["port"] == old["port"]
    assert urlsplit(reset["url"]).port == old["port"] and token_of(reset["url"]) != token_of(old["url"])
    for route in ("tracker.html", "tracker.js", "tracker-icons/Item_Bow.png"):
        assert send(old["url"], route)[0] == 403
    assert view(old["url"])[0] == 403
    assert send(old["url"], "api/tracker-obs", obs_token=token_of(reset["url"]))[0] == 403
    assert read_view(reset["url"])["seed"] == 73
    assert stored(profile) == {"format": 1, "port": old["port"], "token": token_of(reset["url"]), "layout": layout}


def test_failed_reset_keeps_the_working_link_and_file(profile, make, monkeypatch):
    manager = make(profile)
    old = manager.start()
    before = profile.read_bytes()
    target = free_port()
    with occupied(target):
        busy = manager.call("POST", "obs-reset", {"confirmed": True, "port": target})
    assert busy["message"] == text("port_busy_working", port=target) and busy["url"] == old["url"]
    for port in (target, old["port"]):  # a new port, or keeping this one: neither write may switch the token
        with monkeypatch.context() as patch:
            patch.setattr(Path, "replace", fail_replace)
            failed = manager.call("POST", "obs-reset", {"confirmed": True, "port": port})
        assert failed["message"] == text("write_error") and failed["url"] == old["url"]
        assert profile.read_bytes() == before and read_view(old["url"])["seed"] == 73
    assert is_free(target, seconds=0)
    moved = manager.call("POST", "obs-reset", {"confirmed": True, "port": target})
    assert moved["message"] == text("reset_saved") and urlsplit(moved["url"]).port == target
    assert is_free(old["port"]) and read_view(moved["url"])["seed"] == 73


def test_port_change_binds_first_then_saves_and_failures_keep_the_link(profile, make, monkeypatch):
    manager = make(profile)
    old = manager.start()
    before = profile.read_bytes()
    target = free_port()
    with occupied(target):
        busy = manager.call("POST", "obs-port", {"port": target})
    assert busy["message"] == text("port_busy_working", port=target) and busy["url"] == old["url"]

    original_bind = obs.Listener.server_bind

    def forbidden_port(listener):
        if listener.server_address[1] == target:
            raise PermissionError(errno.EACCES, "synthetic excluded port range")
        original_bind(listener)

    with monkeypatch.context() as patch:
        patch.setattr(obs.Listener, "server_bind", forbidden_port)
        denied = manager.call("POST", "obs-port", {"port": target})
    assert denied["message"] == text("bind_error_working", port=target) and denied["url"] == old["url"]
    with monkeypatch.context() as patch:
        patch.setattr(Path, "replace", fail_replace)
        unsaved = manager.call("POST", "obs-port", {"port": target})
    assert unsaved["message"] == text("write_error") and unsaved["url"] == old["url"]
    assert profile.read_bytes() == before and is_free(target, seconds=0) and read_view(old["url"])["seed"] == 73

    same = manager.call("POST", "obs-port", {"port": old["port"]})
    assert same["message"] == text("ready") and same["url"] == old["url"] and profile.read_bytes() == before
    moved = manager.call("POST", "obs-port", {"port": target})
    assert moved["message"] == text("port_saved") and moved["port"] == target
    assert moved["url"] == f"http://127.0.0.1:{target}{prefix(old['url'])}tracker.html"  # same token, new port
    assert stored(profile) | {"port": old["port"]} == json.loads(before)
    assert is_free(old["port"]) and read_view(moved["url"])["seed"] == 73


@pytest.mark.parametrize("port", [None, 0, 1023, 65536, -1, "30000", 30000.0, True, [30000]])
def test_invalid_ports_change_nothing(profile, make, port):
    manager = make(profile)
    before = manager.start()
    saved = profile.read_bytes()
    with pytest.raises(ValueError) as error:
        manager.call("POST", "obs-port", {"port": port})
    assert str(error.value) == text("invalid_port")
    assert manager.snapshot() == before and profile.read_bytes() == saved


def test_explicit_temporary_link_needs_no_start_owner_or_saved_preferences(profile, make):
    manager = make(profile)
    snapshot = manager.call("POST", "obs-temporary", {})
    assert snapshot["serving"] and snapshot["temporary"] and not snapshot["owner"]
    assert snapshot["message"] == text("temporary") and snapshot["port"] == obs_preferences.DEFAULT_PORT
    assert not profile.parent.exists()  # no preferences, token or ownership lock
    token = token_of(snapshot["url"])
    assert valid_token(token) and read_view(snapshot["url"])["seed"] == 73
    assert manager.call("POST", "obs-temporary", {})["url"] == snapshot["url"]
    other = make(profile).call("POST", "obs-temporary", {})
    assert token_of(other["url"]) != token  # per window and per run
    memory = make(None).call("POST", "obs-temporary", {})
    assert memory["temporary"] and read_view(memory["url"])["seed"] == 73
    manager.close()
    assert manager.snapshot()["url"] == "" and is_free(urlsplit(snapshot["url"]).port)
    assert not profile.parent.exists()


def test_temporary_link_is_only_a_fallback_and_reports_its_own_failure(profile, tmp_path, make, monkeypatch):
    manager = make(profile)
    stable = manager.start()
    assert manager.call("POST", "obs-temporary", {}) == stable  # one advertised link: the stable one stays
    original_bind = obs.Listener.server_bind

    def no_random_port(listener):
        if listener.server_address[1] == 0:
            raise OSError(errno.EMFILE, "synthetic socket exhaustion")
        original_bind(listener)

    with monkeypatch.context() as patch:
        patch.setattr(obs.Listener, "server_bind", no_random_port)
        failed = make(tmp_path / "other" / "obs.json").call("POST", "obs-temporary", {})
    assert (failed["serving"], failed["url"], failed["message"]) == (False, "", text("temporary_error"))


def test_stable_and_temporary_credentials_never_cross(profile, tmp_path, make):
    stable = make(profile).start()["url"]
    temporary = make(tmp_path / "other" / "obs.json").call("POST", "obs-temporary", {})["url"]
    for url, foreign in ((stable, temporary), (temporary, stable)):
        assert send(url, path=prefix(foreign) + "tracker.html")[0] == 403
        assert send(url, "api/tracker-obs", obs_token=token_of(foreign))[0] == 403
        assert view(url)[0] == 200


def test_second_window_neither_takes_over_nor_edits_the_owner_link(profile, make):
    owner = make(profile, Tracker(seed=1))
    first = owner.start()
    second = make(profile, Tracker(seed=2))
    before = profile.read_bytes(), profile.stat().st_mtime_ns
    snapshot = second.start()
    assert snapshot["message"] == text("other_owner") and snapshot["port"] == first["port"]
    assert (snapshot["owner"], snapshot["can_apply"], snapshot["can_reset"]) == (False, False, False)
    assert (snapshot["serving"], snapshot["url"]) == (False, "")
    target = free_port()
    assert second.call("POST", "obs-port", {"port": target})["message"] == text("other_owner")
    assert second.call("POST", "obs-reset", {"confirmed": True, "port": target})["message"] == text("other_owner")
    assert second.call("POST", "obs-retry", {})["message"] == text("other_owner")
    layout = DEFAULT_LAYOUT | {"labels": True}
    assert second.call("POST", "obs-layout", {"layout": layout})["layout"] == layout  # this window only
    assert (profile.read_bytes(), profile.stat().st_mtime_ns) == before and is_free(target, seconds=0)
    assert owner.snapshot()["layout"] == DEFAULT_LAYOUT and read_view(first["url"])["seed"] == 1

    temporary = second.call("POST", "obs-temporary", {})
    assert temporary["temporary"] and read_view(temporary["url"])["seed"] == 2
    assert read_view(first["url"])["seed"] == 1  # each window follows its own tracker

    owner.close()
    taken = require_serving(second.call("POST", "obs-retry", {}))
    assert taken["message"] == text("stable_after_temporary") and taken["owner"] and taken["can_apply"]
    assert taken["url"] == first["url"] and not taken["temporary"]
    assert read_view(first["url"])["seed"] == 2 and is_free(urlsplit(temporary["url"]).port)
    assert profile.read_bytes() == before[0]


def test_simultaneous_first_launches_create_exactly_one_token(profile, make):
    windows = [make(profile, Tracker(seed=seed)) for seed in (1, 2)]
    barrier = threading.Barrier(2)
    results = {}

    def launch(index):
        barrier.wait()
        results[index] = windows[index].start()

    threads = [threading.Thread(target=launch, args=(index,)) for index in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(30)
    [owner] = [result for result in results.values() if result["owner"]]
    [other] = [result for result in results.values() if not result["owner"]]
    assert owner["message"] == text("ready") and token_of(owner["url"]) == stored(profile)["token"]
    assert other["message"] == text("other_owner") and other["url"] == ""


CHILD = """
import json, os, sys
from pathlib import Path

from clawshot.app import obs_preferences
from clawshot.ui.obs import ObsManager


class Tracker:
    def obs_snapshot(self):
        return {"seed": 1, "state": None}

    def icon(self, actor):
        return None


obs_preferences.DEFAULT_PORT = int(sys.argv[2])
manager = ObsManager(Tracker(), Path(sys.argv[1]))
print(json.dumps(manager.start()), flush=True)
sys.stdin.readline()
if sys.argv[3] == "close":
    manager.close()  # the app's normal shutdown
os._exit(0)  # after "exit" without close(), the OS alone releases the ownership lock and the port
"""


@contextmanager
def owner_process(profile, port, ending):
    """Another Clawshot process owning the profile's stable link; ``stop()`` ends it ("close" or "exit")."""
    with subprocess.Popen(
        [sys.executable, "-c", CHILD, str(profile), str(port), ending],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        creationflags=WINDOWLESS,
    ) as child:
        try:
            line = child.stdout.readline()
            assert line, child.stderr.read()
            first = json.loads(line)
            assert first["owner"] and first["message"] == text("ready")

            def stop():
                child.stdin.write("stop\n")
                child.stdin.flush()
                assert child.wait(15) == 0

            yield first, stop
        finally:
            if child.poll() is None:
                child.kill()
            child.wait(15)


def test_app_restart_in_another_process_keeps_the_exact_url_while_obs_polls(profile, make, private_default_port):
    with owner_process(profile, private_default_port, "close") as (first, stop):
        before = profile.read_bytes(), profile.stat().st_mtime_ns
        window = make(profile, Tracker(seed=2))
        waiting = window.start()  # across processes, too: never a second owner
        assert waiting["message"] == text("other_owner") and not waiting["owner"] and waiting["url"] == ""
        assert (profile.read_bytes(), profile.stat().st_mtime_ns) == before
        with Poller(first["url"]) as poller:
            poller.wait_for(1)
            stop()
            taken = require_serving(window.call("POST", "obs-retry", {}))
            assert taken["owner"] and taken["url"] == first["url"] and taken["message"] == text("ready")
            poller.wait_for(2)
        assert profile.read_bytes() == before[0]  # the next owner reuses the file, never rewrites it


def test_owner_process_exit_without_close_releases_the_profile(profile, make, private_default_port):
    with owner_process(profile, private_default_port, "exit") as (first, stop):
        assert OwnerLock.acquire(profile.with_name("obs.lock")) is None  # held across processes, never waited on
        window = make(profile, Tracker(seed=2))
        assert window.start()["message"] == text("other_owner")
        stop()
        taken = require_serving(window.call("POST", "obs-retry", {}))  # the OS released ownership on exit
        assert taken["owner"] and taken["url"] == first["url"] and read_view(first["url"])["seed"] == 2


def test_same_port_restart_while_obs_polls_keeps_the_exact_url(profile, make):
    first = make(profile, Tracker(seed=1))
    url = first.start()["url"]
    with Poller(url) as poller:
        poller.wait_for(1)
        first.close()
        second = make(profile, Tracker(seed=2))
        restarted = require_serving(second.start())
        assert restarted["url"] == url and restarted["owner"]
        poller.wait_for(2)


def test_live_link_port_cannot_be_shared_or_taken_over(profile, make):
    manager = make(profile)
    snapshot = manager.start()
    options = [socket.SO_REUSEADDR] + ([socket.SO_REUSEPORT] if hasattr(socket, "SO_REUSEPORT") else [])
    for option in options:
        with socket.socket() as intruder:
            intruder.setsockopt(socket.SOL_SOCKET, option, 1)
            with pytest.raises(OSError):
                intruder.bind(("127.0.0.1", snapshot["port"]))
    assert read_view(snapshot["url"])["seed"] == 73


INVALID_LAYOUTS = {
    "missing key": {key: value for key, value in DEFAULT_LAYOUT.items() if key != "names"},
    "extra key": DEFAULT_LAYOUT | {"seed": 73},
    "truthy flag": DEFAULT_LAYOUT | {"transparent": 1},
    "text flag": DEFAULT_LAYOUT | {"icons": "false"},
    "numeric columns": DEFAULT_LAYOUT | {"columns": 4},
    "too many columns": DEFAULT_LAYOUT | {"columns": "9"},
    "zero columns": DEFAULT_LAYOUT | {"columns": "0"},
    "unknown names": DEFAULT_LAYOUT | {"names": "long"},
    "empty sections": DEFAULT_LAYOUT | {"sections": []},
    "unknown section": DEFAULT_LAYOUT | {"sections": ["items", "logic"]},
    "legacy alias": DEFAULT_LAYOUT | {"sections": ["quest"]},
    "out of order": DEFAULT_LAYOUT | {"sections": ["items", "dungeons"]},
    "duplicate": DEFAULT_LAYOUT | {"sections": ["items", "items"]},
    "text sections": DEFAULT_LAYOUT | {"sections": "items"},
    "not an object": ["transparent"],
    "missing": None,
}


@pytest.mark.parametrize("layout", INVALID_LAYOUTS.values(), ids=list(INVALID_LAYOUTS))
def test_invalid_appearance_changes_nothing(profile, make, layout):
    manager = make(profile)
    before = manager.start()
    saved = profile.read_bytes()
    with pytest.raises(ValueError) as error:
        manager.call("POST", "obs-layout", {"layout": layout})
    assert str(error.value) == text("write_error")
    assert manager.snapshot() == before and profile.read_bytes() == saved


def test_appearance_is_saved_with_the_link_and_a_failed_save_changes_nothing(profile, make, monkeypatch):
    manager = make(profile)
    url = manager.start()["url"]
    layout = {
        "transparent": True,
        "icons": False,
        "labels": True,
        "columns": "8",
        "names": "none",
        "sections": list(TRACKER_SECTIONS),
    }
    saved = manager.call("POST", "obs-layout", {"layout": layout})
    assert saved["layout"] == layout and saved["url"] == url and saved["message"] == text("ready")
    assert stored(profile)["layout"] == layout and stored(profile)["token"] == token_of(url)
    before = profile.read_bytes()
    with monkeypatch.context() as patch:
        patch.setattr(Path, "replace", fail_replace)
        failed = manager.call("POST", "obs-layout", {"layout": DEFAULT_LAYOUT})
    assert failed["layout"] == layout and failed["message"] == text("write_error")
    assert profile.read_bytes() == before
    retried = manager.call("POST", "obs-layout", {"layout": DEFAULT_LAYOUT})
    assert retried["layout"] == DEFAULT_LAYOUT and retried["message"] == text("ready")
    assert stored(profile)["layout"] == DEFAULT_LAYOUT and retried["url"] == url


def test_close_stops_serving_and_releases_the_profile(profile, make):
    manager = make(profile)
    snapshot = manager.start()
    assert read_view(snapshot["url"])["seed"] == 73
    manager.close()
    closed = manager.snapshot()
    assert (closed["serving"], closed["owner"], closed["url"], closed["can_reset"]) == (False, False, "", False)
    assert is_free(snapshot["port"])
    lock = OwnerLock.acquire(profile.with_name("obs.lock"))
    assert lock is not None
    lock.release()
    assert manager.start()["serving"] is False and manager.call("POST", "obs-temporary", {})["serving"] is False
    assert profile.with_name("obs.lock").exists()  # never deleted, cleaned up or guessed stale


def test_memory_only_link_writes_no_file_and_outlives_nothing(make, monkeypatch):
    def forbidden(*args):
        raise AssertionError("a memory-only OBS link touched the preferences folder")

    monkeypatch.setattr(obs_preferences, "write", forbidden)
    monkeypatch.setattr(OwnerLock, "acquire", classmethod(forbidden))
    manager = make(None)
    snapshot = manager.start()
    assert snapshot["serving"] and snapshot["owner"] and snapshot["message"] == text("ready")
    layout = DEFAULT_LAYOUT | {"transparent": True}
    assert manager.call("POST", "obs-layout", {"layout": layout})["layout"] == layout
    assert manager.call("POST", "obs-retry", {})["url"] == snapshot["url"]
    manager.close()
    again = make(None)
    assert again.snapshot()["layout"] == DEFAULT_LAYOUT
    assert token_of(require_serving(again.start())["url"]) != token_of(snapshot["url"])


def test_manager_answers_only_its_own_routes(profile, make):
    manager = make(profile)
    for method, route in (
        ("GET", "obs-port"),
        ("POST", "obs"),
        ("GET", "tracker-obs"),
        ("PUT", "obs"),
        ("POST", "obs-start"),
        ("POST", "obs-close"),
    ):
        with pytest.raises(LookupError):
            manager.call(method, route, {})
    assert manager.call("GET", "obs", {}) == manager.snapshot()
    assert not profile.parent.exists()  # reading the state never claims or writes anything


def test_obs_preferences_never_use_the_source_checkout():
    with pytest.raises(ValueError):
        ObsManager(Tracker(), SOURCE_ROOT / "obs.json")


def test_page_assets_view_and_icons_are_the_only_reads(served):
    tracker, url = served
    for route, content_type in (
        ("tracker.html", "text/html"),
        ("tracker.js", "text/javascript"),
        ("tracker.css", "text/css"),
        ("style.css", "text/css"),
    ):
        status, headers, content = send(url, route)  # the page's own requests: the private path alone
        assert status == 200 and content == (STATIC / route).read_bytes()
        assert headers["content-type"] == content_type + "; charset=utf-8"
        assert_private(headers)
    status, headers, content = view(url)
    assert status == 200 and headers["content-type"] == "application/json; charset=utf-8"
    assert json.loads(content) == tracker.view | {"view_revision": obs.view_revision()}
    assert_private(headers)
    status, headers, content = send(url, "tracker-icons/Item_Bow.png")
    assert (status, headers["content-type"], content) == (200, "image/png", PNG)
    assert tracker.reads == ["view", "Item_Bow"] and tracker.forbidden == []


def test_view_needs_the_obs_header_and_never_accepts_the_app_header(served):
    tracker, url = served
    token = token_of(url)
    for headers in (
        {},
        {"X-Clawshot-OBS-Token": obs_preferences.new_token()},
        {"X-Clawshot-OBS-Token": token.swapcase()},
        {"X-Clawshot-OBS-Token": token[:-1]},
        {"X-Clawshot-OBS-Token": token + "x"},
        {"X-Clawshot-OBS-Token": "é"},
        {"X-Clawshot-Token": token},
        {"Authorization": f"Bearer {token}"},
    ):
        status, returned, content = send(url, "api/tracker-obs", headers=headers)
        assert status == 403, headers
        assert token.encode() not in content
        assert_private(returned)
    assert tracker.reads == []


def test_every_route_needs_the_private_path(served):
    tracker, url = served
    token = token_of(url)
    for path in (
        f"/o/{obs_preferences.new_token()}/tracker.html",
        f"/o/{token.swapcase()}/tracker.html",
        f"/o/{token}x/tracker.html",
        f"/o/{token[:-1]}/tracker.html",
        f"/o/{token}",
        f"/o/{token}%2Ftracker.html",
        f"/o//{token}/tracker.html",
        f"/s/{token}/tracker.html",
        f"/{token}/tracker.html",
        f"/o/{token.upper()}/api/tracker-obs",
        f"/o/{obs_preferences.new_token()}/api/tracker-obs",
        f"/o/{obs_preferences.new_token()}/tracker-icons/Item_Bow.png",
        "/o/",
        "/",
    ):
        status, _, content = send(url, path=path, obs_token=token)
        assert status == 403, path
        assert token.encode() not in content
    assert tracker.reads == []


def test_hostile_host_origin_and_fetch_site_are_refused(served):
    tracker, url = served
    port = urlsplit(url).port
    origin = f"http://127.0.0.1:{port}"
    other = free_port()
    for headers in (
        {"Host": "attacker.example"},
        {"Host": f"localhost:{port}"},
        {"Host": "127.0.0.1"},
        {"Host": f"127.0.0.1:{other}"},
        {"Origin": "https://untrusted.example"},
        {"Origin": "null"},
        {"Origin": f"http://127.0.0.1:{other}"},
        {"Origin": f"http://localhost:{port}"},
        {"Sec-Fetch-Site": "cross-site"},
    ):
        for route in ("tracker.html", "api/tracker-obs", "tracker-icons/Item_Bow.png"):
            status, returned, _ = send(url, route, headers=headers, obs_token=token_of(url))
            assert status == 403, (headers, route)
            assert_private(returned)
    assert tracker.reads == []
    for headers in ({"Origin": origin}, {"Sec-Fetch-Site": "same-origin"}, {"Sec-Fetch-Site": "none"}):
        assert view(url, headers=headers)[0] == 200
    page = prefix(url) + "tracker.html"
    assert status_of(exchange(port, f"GET {page} HTTP/1.1\r\n\r\n".encode())) == 403  # no Host at all
    assert status_of(exchange(port, f"GET {origin}{page} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\n\r\n".encode())) == 403


CONTROL_ROUTES = (
    "",
    "index.html",
    "app.js",
    "updates.js",
    "TRACKER.HTML",
    "tracker.html/",
    "./tracker.html",
    "../tracker.html",
    "%74racker.html",
    "tracker.html?file=spoiler.json",
    "static/tracker.html",
    "tracker-icons",
    "api/",
    "api/schema",
    "api/job",
    "api/seeds",
    "api/tracker",
    "api/tracker-obs/",
    "api/tracker-obs?seed=other",
    "api/tracker-configure",
    "api/tracker-mark",
    "api/tracker-clear-marks",
    "api/tracker-browse",
    "api/obs",
    "api/obs-port",
    "api/obs-reset",
    "api/obs-temporary",
    "api/obs-layout",
    "api/updates",
    "api/generate",
    "api/select-seed",
    "api/result",
    "api/open",
    "api/play",
    "api/browse",
    "api/copy-emulator",
    "api/save-preset",
    "s/x/api/schema",
)


def test_app_routes_and_other_files_do_not_exist_on_the_obs_link(served):
    tracker, url = served
    token = token_of(url)
    for route in CONTROL_ROUTES:
        status, returned, content = send(url, route, obs_token=token, headers={"X-Clawshot-Token": token})
        assert status == 404, route
        assert token.encode() not in content
        assert_private(returned)
    assert tracker.reads == [] and tracker.forbidden == []


def test_only_get_is_answered_and_no_request_is_echoed(served):
    tracker, url = served
    token = token_of(url)
    port = urlsplit(url).port
    body = json.dumps({"seed": "C:/elsewhere", "confirmed": True, "port": 1024, "show_locations": True}).encode()
    for method in ("POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"):
        for route in ("tracker.html", "api/tracker-obs", "tracker-icons/Item_Bow.png", "api/tracker-configure"):
            status, returned, _ = send(
                url,
                route,
                method=method,
                body=None if method in ("OPTIONS", "HEAD") else body,
                headers={"Content-Type": "application/json", "X-Clawshot-Token": token},
                obs_token=token,
            )
            assert status == 405 and returned["allow"] == "GET", (method, route)
            assert_private(returned)
    large = send(url, "api/tracker-configure", method="POST", body=b"x" * 300_000, obs_token=token)
    assert large[0] == 405  # answered, not reset, although its body was never read
    page = prefix(url) + "tracker.html"
    host = f"Host: 127.0.0.1:{port}\r\n"
    for request, status in (
        (f"BREW {page} HTTP/1.1\r\n{host}\r\n", 501),
        (f"GET {page} HTTP/1.1 extra\r\n{host}\r\n", None),  # malformed: a bare reply, no request line echoed
        (f"GET {page} HTTP/9.9\r\n{host}\r\n", None),
        ("GARBAGE\r\n\r\n", None),
    ):
        reply = exchange(port, request.encode())
        assert status_of(reply) == status and reply
        assert token.encode() not in reply and b"GARBAGE" not in reply and b"BREW" not in reply
    assert tracker.reads == [] and tracker.forbidden == []


MALFORMED_ICONS = (
    "tracker-icons/../tracker.png",
    "tracker-icons/Item-Bow.png",
    "tracker-icons/Item_Bow.PNG",
    "tracker-icons/Item_Bow",
    "tracker-icons/.png",
    "tracker-icons/_.png",
    "tracker-icons/Item%5FBow.png",
    "tracker-icons/It%C3%A9m.png",
    "tracker-icons/Item_Bow.png/x.png",
    "tracker-icons//Item_Bow.png",
    "tracker-icons/C:/Item_Bow.png",
)


def test_icons_are_safe_actor_ids_answered_by_the_tracker_only(served):
    tracker, url = served
    for route in MALFORMED_ICONS:
        status, returned, _ = send(url, route)
        assert status == 404, route
        assert_private(returned)
    assert tracker.reads == []  # malformed names never reach the tracker
    tracker.images["Item_Broken"] = OSError("C:/Players/Secret/icon-cache/Item_Broken.png")
    for actor in ("Item_Missing", "Item_Broken"):
        status, _, content = send(url, f"tracker-icons/{actor}.png")
        assert status == 404 and b"Secret" not in content
    assert tracker.reads == ["Item_Missing", "Item_Broken"]


def test_view_failures_reveal_no_paths_or_tokens(served):
    tracker, url = served
    tracker.failure = OSError("C:/Players/Secret/seed-73/spoiler.json is unreadable")
    status, headers, content = view(url)
    assert status == 500 and b"Secret" not in content and b"spoiler" not in content
    assert token_of(url).encode() not in content
    assert_private(headers)
    tracker.failure = None
    assert read_view(url)["seed"] == 73  # the listener keeps serving
