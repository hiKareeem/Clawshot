"""Long-lived OBS credentials get only the inventory display tree, including at future nested fields."""

import json
from copy import deepcopy

import pytest
from obs_support import obs_request
from test_tracker_options import NODE, obs_snapshot, render_tracker
from test_ui import request, running_server

from clawshot.app.preferences import Preferences
from clawshot.ui.obs_projection import project_obs
from clawshot.ui.server import Application
from clawshot.ui.tracker import TrackerController

SECRET = "private-canary-not-for-OBS"


def private_snapshot():
    data = obs_snapshot(held=True)
    data |= {"seed_path": SECRET, "save_folder": SECRET, "save_path": SECRET, "slots": [{"path": SECRET}]}
    data["warnings"] = [SECRET]
    state = data["state"]
    state["seed"] |= {"settings_string": SECRET, "settings": {"future": SECRET}, "entrances": SECRET}
    state |= {
        "logic": SECRET,
        "identity": {"status": "mismatch", "detail": SECRET},
        "future": SECRET,
        "warnings": [SECRET],
        "show_locations": True,
    }
    state["dungeon_icons"] = {"small_key": "Item_Dungeon_SmallKey", "future": SECRET}
    state["dungeons"][1]["future"] = SECRET
    state["dungeons"][1]["small_keys"] |= {"held": 3, "found": 4, "first_found": SECRET, "future": SECRET}
    state["items"][0]["future"] = SECRET
    state["items"].append(
        {
            "id": "bottles",
            "label": "Bottles",
            "group": "items",
            "held": True,
            "basis": "slots",
            "count": 1,
            "contents": [{"content": "Milk", "source_path": SECRET, "future": {"value": SECRET}}],
        }
    )
    state["hearts"] = {"containers": 5, "pieces": 2, "future": SECRET}
    state["skulltula_checks"]["future"] = SECRET
    state["areas"] = [
        {
            "name": "Invented field",
            "collected": 1,
            "total": 3,
            "checks": [{"item": SECRET}],
            "marked": SECRET,
            "skipped": SECRET,
            "in_logic": SECRET,
            "restock": SECRET,
            "future": SECRET,
        }
    ]
    return data


def test_projection_removes_paths_spoilers_and_future_fields_at_every_level():
    result = project_obs(private_snapshot())
    assert SECRET not in json.dumps(result)
    assert result["state"]["seed"] == {"seed": 1}
    assert result["state"]["areas"] == [{"name": "Invented field", "collected": 1, "total": 3}]
    assert result["state"]["items"][-1]["contents"] == [{"content": "Milk"}]
    assert result["state"]["dungeons"][1]["small_keys"] == {"held": 3, "found": 4, "total": 5}
    assert result["warnings"] == result["state"]["warnings"] == []
    assert result["show_locations"] is result["state"]["show_locations"] is False


def test_projection_does_not_modify_or_share_mutable_app_state():
    data = private_snapshot()
    before = deepcopy(data)
    result = project_obs(data)
    result["state"]["items"][-1]["contents"][0]["content"] = "Changed in OBS"
    result["state"]["dungeons"][1]["small_keys"]["held"] = 9
    result["state"]["areas"][0]["collected"] = 0
    assert data == before


@pytest.mark.parametrize("status", ["unconfigured", "waiting", "error", "stale"])
def test_empty_or_error_view_never_exposes_a_seed_or_save_path(status):
    data = {"status": status, "state": None, "revision": 4, "warnings": [SECRET], "seed_path": SECRET}
    assert project_obs(data) == {
        "status": status,
        "state": None,
        "revision": 4,
        "warnings": [],
        "show_locations": False,
    }


@pytest.mark.parametrize("bad", [{"path": SECRET}, [SECRET], float("nan"), float("inf")])
def test_known_scalar_fields_cannot_smuggle_nested_data_or_nonfinite_numbers(bad):
    data = obs_snapshot()
    data["state"]["items"][0]["count"] = bad
    data["state"]["hearts"]["capacity"] = bad
    data["state"]["seed"]["seed"] = bad
    view = project_obs(data)
    assert "count" not in view["state"]["items"][0]
    assert "capacity" not in view["state"]["hearts"]
    assert view["state"]["seed"] == {}
    assert SECRET not in json.dumps(view, allow_nan=False)


def test_controller_view_omits_private_fields_without_changing_the_app_model(monkeypatch):
    controller = TrackerController()
    legacy = private_snapshot()
    before = deepcopy(legacy)
    monkeypatch.setattr(controller.session, "snapshot", lambda: deepcopy(legacy))
    view = controller.obs_snapshot()
    assert SECRET not in json.dumps(view)
    assert view["state"]["items"][-1]["contents"][0]["content"] == "Milk"
    assert controller.snapshot()["seed_path"] == SECRET
    assert legacy == before


@pytest.mark.skipif(NODE is None, reason="Node is needed for the shipped inventory renderer")
def test_safe_projection_still_renders_bottles_keys_and_area_counts(tmp_path):
    rendered = render_tracker(
        tmp_path,
        project_obs(private_snapshot()),
        obs=True,
        fragment="#sections=dungeons,collection,items,areas&labels=1",
    )
    assert any("Bottles" in cell["label"] and "Milk" in cell["label"] for cell in rendered["cells"])
    assert any("3 held" in cell["label"] for cell in rendered["cells"])
    assert rendered["areas"] == ["Invented field1 / 3"]
    assert SECRET not in json.dumps(rendered)


def test_real_main_and_obs_credentials_cannot_cross_authorization_scopes():
    with running_server(Application(preferences=Preferences())) as server:
        snapshot = obs_request(server)
        assert snapshot[0] == 200 and snapshot[2]["state"] is None
        info = request(server, "obs")[2]
        assert info["enabled"] and info["serving"] and info["temporary"]
        assert server.token not in info["url"]
        assert obs_request(server, headers={"X-Clawshot-OBS-Token": server.token})[0] == 403
        observer_token = info["url"].split("/o/", 1)[1].split("/", 1)[0]
        assert request(server, "schema", headers={"X-Clawshot-Token": observer_token})[0] == 403
        assert request(server, "schema", token=False, headers={"X-Clawshot-OBS-Token": observer_token})[0] == 403
        assert request(server, "tracker-obs")[0] == 404
        assert request(server, "", path=server.prefix + "tracker.html")[0] == 404
        assert server.app.jobs.snapshot()["status"] == "idle"
