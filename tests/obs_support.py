"""Synthetic caller fixtures: explicitly start a temporary OBS listener, never a normal app or fixed user port."""

from types import SimpleNamespace
from urllib.parse import urlsplit

from test_ui import request

from clawshot.ui.obs import ObsManager


def obs_request(server, route="tracker-obs", body=None, *, relative=None, token=True, headers=None):
    if server.app.obs is None:
        server.app.obs = ObsManager(server.app.tracker, None)
        state = server.app.obs.call("POST", "obs-temporary", {})
        assert state["serving"], state
    address = urlsplit(server.app.obs.snapshot()["url"])
    prefix = address.path.rsplit("/", 1)[0] + "/"
    observer = SimpleNamespace(server_port=address.port, prefix=prefix)
    outgoing = {"X-Clawshot-OBS-Token": prefix.split("/")[2]} if token else {}
    outgoing.update(headers or {})
    return request(
        observer,
        route,
        body,
        token=False,
        headers=outgoing,
        path=prefix + relative if relative is not None else None,
    )
