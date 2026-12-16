"""A player share string replays the real synthetic pipeline, not a second settings codec."""

import base64
import json
import zlib
from pathlib import Path

import pytest
from test_app import app_source as app_source
from test_app import synthetic_run, synthetic_spec, wait_job
from test_ui import request, running_server

from clawshot.app import Jobs
from clawshot.app.sharing import share_settings
from clawshot.generate import Settings
from clawshot.ui.server import Application


@pytest.mark.parametrize(
    "wrapper",
    ["`{}`", "'{}'", '"{}"', "```{}```", "```\n{}\n```", "```text\r\n{}\r\n```", "```json {} ```"],
)
def test_pasted_wrappers_work_for_apply_replay_and_carry(wrapper):
    app = Application(spec=synthetic_spec())
    try:
        recipe = Settings(fast_start=("kaepora",)).to_string()
        shared = share_settings(recipe)
        body = {"settings_string": " \n" + wrapper.format(shared) + " \t", "seed": 42}
        for route in ("import-settings", "shared-seed", "carry-settings"):
            assert app.call("POST", route, body)["share_string"] == shared
        body["settings_string"] = wrapper.format(share_settings(recipe, "0.0.1"))
        assert app.call("POST", "carry-settings", body)["source_version"] == "0.0.1"
        for route in ("import-settings", "shared-seed"):
            with pytest.raises(ValueError, match="needs Clawshot-0.0.1"):
                app.call("POST", route, body)
    finally:
        app.close()


@pytest.mark.parametrize("payload", ["CS1.!", "CS1.eA", "broken"])
def test_unreadable_paste_explains_recovery_without_decoder_details(payload):
    app = Application(spec=synthetic_spec())
    try:
        for route in ("import-settings", "shared-seed"):
            with pytest.raises(ValueError, match="Paste the whole settings string again"):
                app.call("POST", route, {"settings_string": share_settings(payload), "seed": 42})
    finally:
        app.close()


def test_wrappers_do_not_repair_invalid_recipes():
    app = Application(spec=synthetic_spec())
    try:
        raw = zlib.compress(b'{"unknown_option":true}')
        invalid = base64.urlsafe_b64encode(raw).decode().rstrip("=")
        broken = base64.urlsafe_b64encode(raw[:-1] + bytes([raw[-1] ^ 1])).decode().rstrip("=")
        good = share_settings("CS1")
        for value in (
            good[:-1] + "`1",
            "`" + good,
            "'" + good + '"',
            "``" + good + "``",
            "```text\n" + good + "\nmore```",
            "`CS1`",
            "`" + share_settings("CS1." + invalid) + "`",
            "`" + share_settings("CS1." + broken) + "`",
        ):
            for route in ("import-settings", "shared-seed", "carry-settings"):
                with pytest.raises(ValueError):
                    app.call("POST", route, {"settings_string": value, "seed": 42})
    finally:
        app.close()


def test_shared_seed_replays_identical_output_and_other_versions_cannot_start_work(app_source, tmp_path):
    app = Application(Jobs(synthetic_run), spec=synthetic_spec())
    with running_server(app) as server:
        assert request(server, "shared-seed", {"seed": 42, "settings_string": "Clawshot-99.0:CS1"})[0] == 400
        assert request(server, "shared-seed", {"seed": 42, "settings_string": "CS1"})[0] == 400
        assert request(server, "job")[2]["status"] == "idle"
        imported = request(server, "shared-seed", {"seed": 42, "settings_string": share_settings("CS1")})[2]
        results = []
        for name in ("one", "two"):
            assert (
                request(
                    server,
                    "generate",
                    {
                        "dump": str(app_source),
                        "output": str(tmp_path / name),
                        "seed": imported["seed"],
                        "settings": imported["settings_string"],
                    },
                )[0]
                == 200
            )
            wait_job(app.jobs)
            state = request(server, "job")[2]
            assert state["status"] == "succeeded", state
            results.append(state["result"])
        assert results[0]["output_sha256"] == results[1]["output_sha256"]
        assert results[0]["share_string"] == share_settings(results[0]["settings_string"])

        def files(root):
            return {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}

        assert files(Path(results[0]["output"])) == files(Path(results[1]["output"]))


@pytest.mark.parametrize("enabled", [False, True])
def test_old_story_skip_share_strings_cannot_reenable_the_withdrawn_option(enabled):
    payload = {"skippable_story": enabled, "fast_start": ["kaepora"]}
    text = "CS1." + base64.urlsafe_b64encode(zlib.compress(json.dumps(payload).encode())).decode().rstrip("=")
    app = Application(Jobs(synthetic_run), spec=synthetic_spec())
    with running_server(app) as server:
        status, _, result = request(server, "shared-seed", {"seed": 42, "settings_string": share_settings(text)})
        if enabled:
            assert status == 400
            assert "Skippable story dialogue isn't available yet" in result["error"]
        else:
            assert status == 200
            assert result["values"]["fast_start"] == ["kaepora"]
            assert "skippable_story" not in result["values"]
        assert request(server, "job")[2]["status"] == "idle"


@pytest.mark.parametrize("number, refused", [(0, True), (6, False)])
def test_paired_shared_recipe_and_generation_validate_the_numbered_map(tmp_path, number, refused):
    settings = Settings(door_of_time="open", dungeon_entrances="paired")
    app = Application(Jobs())
    source = tmp_path / "empty-source"
    source.mkdir()
    try:
        with running_server(app) as server:
            text = settings.to_string()
            preview = request(server, "import-settings", {"settings_string": share_settings(text)})
            assert preview[0] == 200, preview
            shared = request(server, "shared-seed", {"seed": number, "settings_string": share_settings(text)})
            assert shared[0] == (400 if refused else 200), shared
            started = request(
                server,
                "generate",
                {"seed": number, "settings": text, "dump": str(source), "output": str(tmp_path / "output")},
            )
            assert started[0] == (400 if refused else 200), started
            if refused:
                assert "age_return_guarantee" in shared[2]["error"], shared
                assert "age_return_guarantee" in started[2]["error"], started
                assert app.jobs.snapshot()["status"] == "idle"
            else:
                assert shared[2]["seed"] == number
                assert Settings.from_string(shared[2]["settings_string"]) == settings
                state = wait_job(app.jobs)
                # The real worker must get past settings validation. This deliberately empty
                # source fails dump validation, never builds a seed or substitutes a fake worker.
                assert state["status"] == "failed", state
                assert "age_return_guarantee" not in str(state["error"]), state
                assert not (tmp_path / "output").exists()
    finally:
        app.jobs.close()
