"""The same setting at CLI/app and the entrance spoiler at HTTP/renderer boundaries."""

import json

import pytest
from obs_support import obs_request
from test_dungeon_entrances import swapped as swapped
from test_tracker_logic_ui import snapshot
from test_tracker_options import NODE, render_tracker
from test_ui import request, running_server

from clawshot.__main__ import main
from clawshot.app.preferences import Preferences
from clawshot.app.schema import validate
from clawshot.generate import Seed, play_note, spoiler
from clawshot.generate.entrances import metadata
from clawshot.ui.server import Application


def test_paired_value_replays_between_cli_and_app(capsys):
    assert main(["--dungeon-entrances", "paired", "--print-settings"]) == 0
    text = capsys.readouterr().out.strip()
    settings = validate(text=text)
    assert settings.dungeon_entrances == "paired"
    assert validate({"dungeon_entrances": "paired"}).to_string() == text
    assert main(["--settings", text, "--dungeon-entrances", "off", "--print-settings"]) == 0
    assert capsys.readouterr().out.strip() == "CS1"
    with pytest.raises(ValueError, match="complete world"):
        validate({"dungeon_entrances": "paired", "areas": ["KokiriForest"], "goal": "True"})


def test_revealed_http_connections_never_reach_obs(tmp_path, swapped):
    number, settings, world = swapped
    seed = Seed(world, number, settings, {}, [], [])
    output = tmp_path / "seed"
    output.mkdir()
    (output / "spoiler.json").write_text(json.dumps(spoiler(seed)), encoding="utf-8")
    (output / "play-note.md").write_text(play_note(seed), encoding="utf-8")
    with running_server(Application(preferences=Preferences())) as server:
        status, _, data = request(server, "tracker-configure", {"seed": str(output)})
        assert status == 200, data
        assert "entrances" not in data["state"]
        assert data["state"]["logic"]["available"], data["state"]["logic"]
        status, _, refused = request(server, "tracker-configure", {"seed": str(output), "show_locations": True})
        assert status == 400, refused
        status, _, data = request(
            server,
            "tracker-configure",
            {"seed": str(output), "show_locations": True, "confirmed": True},
        )
        assert status == 200, data
        assert data["state"]["entrances"] == metadata(world)
        obs = obs_request(server)[2]
        assert "entrances" not in obs["state"]
        assert "entrances" not in obs["state"]["seed"]
        assert obs["state"]["show_locations"] is False


@pytest.mark.skipif(NODE is None, reason="Node is needed for shipped renderer proof")
def test_renderer_shows_reciprocal_routes_only_after_reveal_and_never_in_obs(tmp_path, swapped):
    _, _, world = swapped
    data = snapshot()
    data["state"]["entrances"] = metadata(world)
    hidden = render_tracker(tmp_path, data, obs=False)
    assert not any(row["shown"] for row in hidden["entrances"])
    data["state"]["show_locations"] = True
    shown = render_tracker(tmp_path, data, obs=False)
    text = " ".join(row["text"] for row in shown["entrances"] if row["shown"])
    assert "Fire Temple → Forest Temple" in text
    assert "Shadow Temple" not in text
    assert "Spirit Temple" not in text
    assert "KF Outside Deku Tree" in text
    obs = render_tracker(tmp_path, data, obs=True)
    assert not any(row["shown"] for row in obs["entrances"])
