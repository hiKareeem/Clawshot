"""Consent and notices exercise the real local API and shipped controller, never GitHub."""

import json
import shutil
import socket
import subprocess
import time

import pytest
from test_app import synthetic_run, synthetic_spec
from test_ui import request, running_server

from clawshot.app import Jobs
from clawshot.app.preferences import Preferences
from clawshot.app.updates import UpdateChecker
from clawshot.ui.server import ASSETS, Application

RELEASE = {
    "tag_name": "v0.3.10",
    "html_url": "https://github.com/hiKareeem/Clawshot/releases/tag/v0.3.10",
    "draft": False,
    "prerelease": False,
}


@pytest.fixture(autouse=True)
def clear_update_override(monkeypatch):
    monkeypatch.delenv("CLAWSHOT_NO_UPDATE_CHECK", raising=False)


def make_app(tmp_path, calls):
    preferences = Preferences(tmp_path / "config/paths.json")

    def fetch():
        calls.append("latest")
        return RELEASE

    checker = UpdateChecker(preferences, "0.3.9", fetcher=fetch, clock=lambda: 100000)
    return Application(Jobs(synthetic_run), spec=synthetic_spec(), preferences=preferences, updates=checker)


def settled(checker):
    deadline = time.monotonic() + 3
    while checker.snapshot()["checking"] and time.monotonic() < deadline:
        time.sleep(0.005)
    state = checker.snapshot()
    assert not state["checking"], state
    return state


@pytest.mark.parametrize("enabled", [False, True])
def test_consent_answer_survives_restart_and_controls_the_only_fetch(tmp_path, enabled):
    calls = []
    app = make_app(tmp_path, calls)
    with running_server(app) as server:
        original = request(server, "schema")[2]
        assert original["updates"]["consent"] is None
        assert request(server, "updates/start", {})[0] == 200
        assert calls == []
        assert request(server, "updates/consent", {"enabled": enabled})[0] == 200
        state = settled(app.updates)
        assert state["consent"] is enabled
        assert bool(state["release"]) is enabled
        assert request(server, "schema")[2]["settings_string"] == original["settings_string"]
    restarted = make_app(tmp_path, calls)
    try:
        assert restarted.updates.snapshot()["consent"] is enabled
        restarted.updates.start()
        settled(restarted.updates)
        assert calls == (["latest"] if enabled else [])
    finally:
        restarted.close()


def test_live_off_hides_notice_and_version_dismissal_is_persistent(tmp_path):
    calls = []
    app = make_app(tmp_path, calls)
    with running_server(app) as server:
        request(server, "updates/consent", {"enabled": True})
        release = settled(app.updates)["release"]
        assert release == {"version": "0.3.10", "url": RELEASE["html_url"]}
        assert request(server, "updates/consent", {"enabled": False})[2]["release"] is None
        assert request(server, "updates/consent", {"enabled": True})[2]["release"] == release
        assert request(server, "updates/dismiss", {"version": release["version"]})[2]["release"] is None
        assert calls == ["latest"]
    restarted = make_app(tmp_path, calls)
    try:
        assert restarted.updates.snapshot()["release"] is None
        assert restarted.updates.snapshot()["consent"] is True
    finally:
        restarted.close()


@pytest.mark.parametrize("bad", [None, "yes", 1, {}, []])
def test_http_consent_does_not_coerce_unanswered_or_other_types_to_yes(tmp_path, bad):
    calls = []
    app = make_app(tmp_path, calls)
    with running_server(app) as server:
        assert request(server, "updates/consent", {"enabled": bad})[0] == 400
        assert request(server, "updates")[2]["consent"] is None
        assert calls == []


def test_nested_update_preferences_are_detached_and_do_not_erase_paths(tmp_path):
    app = make_app(tmp_path, [])
    try:
        app.preferences.remember("dump", "synthetic/game/romfs")
        app.updates.set_consent(True)
        settled(app.updates)
        copied = app.preferences.snapshot()
        copied["release_updates"]["consent"] = False
        copied["release_updates"]["release"]["version"] = "9.9.9"
        restored = Preferences(app.preferences.path).snapshot()
        assert restored["dump"] == "synthetic/game/romfs"
        assert restored["release_updates"]["consent"] is True
        assert app.updates.snapshot()["release"]["version"] == "0.3.10"
    finally:
        app.close()


def test_tracker_schema_and_generator_cli_start_with_no_socket_or_fetch(tmp_path, monkeypatch, capsys):
    from clawshot.__main__ import main

    calls = []
    app = make_app(tmp_path, calls)
    app.preferences.remember(
        "release_updates", {"consent": True, "checked_at": None, "release": None, "dismissed": None}
    )

    def forbidden(*args, **kwargs):
        pytest.fail("A passive tracker/schema/CLI operation opened a socket")

    monkeypatch.setattr(socket, "socket", forbidden)
    try:
        assert app.call("GET", "schema", {})["updates"]["consent"] is True
        assert app.call("GET", "tracker", {})["state"] is None
        assert app.call("GET", "obs", {})["enabled"] is False
        assert main(["--print-settings"]) == 0
        assert capsys.readouterr().out.strip()
        assert calls == []
    finally:
        app.close()


# A minimal DOM runs the actual isolated controller under Node; no optional browser/package is a test dependency.
CONTROLLER = r"""
const fs = require('node:fs'), vm = require('node:vm');
const input = JSON.parse(fs.readFileSync(0, 'utf8'));
const elements = {};
function el(id) {
  return elements[id] ||= {hidden:false, open:false, textContent:'', checked:false, indeterminate:false,
    listeners:{}, addEventListener(name, fn) { this.listeners[name] = fn; },
    showModal() { this.open = true; }, close() { this.open = false; }};
}
let timer, pending;
const context = {window:{}, document:{getElementById:el},
  setTimeout(fn) { timer=fn; return 1; }, clearTimeout() { timer=null; }};
vm.runInNewContext(fs.readFileSync(process.argv[2], 'utf8'), context);
let state = input.initial, calls=[];
async function api(route, body) {
  calls.push({route,body});
  if (route === 'updates/start' && input.deferred) return await new Promise(resolve => {pending=resolve;});
  if (route === 'updates/consent') state = {...state, consent:body.enabled, checking:false,
    release:body.enabled ? input.release || null : null};
  if (route === 'updates/dismiss') state = {...state, release:null};
  return state;
}
(async () => {
  context.window.ClawshotUpdates.start(state, api);
  await Promise.resolve(); await Promise.resolve();
  for (const action of input.actions || []) {
    if (action.resolve) pending(action.resolve);
    else {
      const target=el(action.id);
      if ('checked' in action) target.checked=action.checked;
      await target.listeners[action.event || 'click']({preventDefault(){}});
    }
    await Promise.resolve(); await Promise.resolve();
  }
  console.log(JSON.stringify({calls, open:el('release-consent-dialog').open,
    checked:el('release-update-toggle').checked, unanswered:el('release-update-toggle').indeterminate,
    hidden:el('release-banner').hidden, version:el('release-version').textContent,
    url:el('release-link').href, status:el('release-update-status').textContent}));
})();
"""


def controller(tmp_path, initial, **options):
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node is optional; needed only for the update-notice controller test")
    runner = tmp_path / "updates.cjs"
    runner.write_text(CONTROLLER, encoding="utf-8")
    result = subprocess.run(
        [node, str(runner), str(ASSETS / "updates.js")],
        input=json.dumps({"initial": initial, **options}),
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode == 0, {"stdout": result.stdout, "stderr": result.stderr}
    return json.loads(result.stdout)


def state(consent=None, release=None, checking=False, forced_off=False):
    return {"consent": consent, "release": release, "checking": checking, "forced_off": forced_off}


@pytest.mark.parametrize("answer", [False, True])
def test_prompt_answers_close_and_change_toggle_without_restart(tmp_path, answer):
    initial = controller(tmp_path, state())
    assert initial["open"] and initial["unanswered"] and initial["hidden"]
    assert initial["calls"] == []
    after = controller(tmp_path, state(), actions=[{"id": "release-consent-yes" if answer else "release-consent-no"}])
    assert not after["open"] and not after["unanswered"]
    assert after["checked"] is answer
    assert after["calls"] == [{"route": "updates/consent", "body": {"enabled": answer}}]


def test_banner_renders_version_link_and_dismiss_action(tmp_path):
    release = {"version": "0.3.10", "url": RELEASE["html_url"]}
    visible = controller(tmp_path, state(True, release))
    assert not visible["open"] and not visible["hidden"]
    assert visible["version"] == release["version"] and visible["url"] == release["url"]
    dismissed = controller(tmp_path, state(True, release), actions=[{"id": "release-dismiss"}])
    assert dismissed["hidden"] and dismissed["checked"]
    assert dismissed["calls"][-1] == {"route": "updates/dismiss", "body": {"version": release["version"]}}


def test_late_start_reply_cannot_redisplay_notice_after_live_off(tmp_path):
    release = {"version": "0.3.10", "url": RELEASE["html_url"]}
    output = controller(
        tmp_path,
        state(True),
        deferred=True,
        actions=[
            {"id": "release-update-toggle", "event": "change", "checked": False},
            {"resolve": state(True, release)},
        ],
    )
    assert output["hidden"] and not output["checked"]
    assert [call["route"] for call in output["calls"]] == ["updates/start", "updates/consent"]


def test_environment_override_is_explained_without_starting_a_check(tmp_path):
    output = controller(tmp_path, state(True, forced_off=True))
    assert output["calls"] == [] and output["hidden"]
    assert "CLAWSHOT_NO_UPDATE_CHECK" in output["status"]


@pytest.mark.parametrize("kind", ["offline", "timeout", "rate_limit", "bad_json"])
def test_failed_check_is_silent_over_http_and_does_not_retry(tmp_path, caplog, kind):
    from urllib.error import HTTPError

    errors = {
        "offline": OSError("offline"),
        "timeout": TimeoutError("timed out"),
        "rate_limit": HTTPError("https://api.github.com", 429, "rate limited", {}, None),
        "bad_json": json.JSONDecodeError("bad reply", "?", 0),
    }
    calls = []
    app = make_app(tmp_path, calls)

    def fail():
        calls.append(kind)
        raise errors[kind]

    app.updates = UpdateChecker(app.preferences, "0.3.9", fetcher=fail, clock=lambda: 100000)
    with running_server(app) as server:
        assert request(server, "updates/consent", {"enabled": True})[0] == 200
        settled(app.updates)
        status, _, view = request(server, "updates")
        assert status == 200 and view["release"] is None and "error" not in view
        assert request(server, "updates/start", {})[0] == 200
        assert calls == [kind]
        assert len(caplog.records) == 1, caplog.text
