"""One read-only Play line on the actual page; synthetic launcher files, no screenshots or native starts."""

from importlib.metadata import version
from types import SimpleNamespace

import pytest
from test_app_launch_line import launch_profiles
from test_pack_longshot4 import files, write_json
from test_ui import running_server
from test_ui_browser import browser_page as browser_page

from clawshot.app.preferences import Preferences
from clawshot.ui.server import Application


def launch_screen(tmp_path, home):
    preferences = Preferences(tmp_path / "preferences/paths.json")
    preferences.remember("game", str(home.launcher))
    app = Application(preferences=preferences)
    app.selected = {
        "seed": 7,
        "shuffled": 1,
        "resources": 1,
        "settings_string": "CS1",
        "clawshot_version": version("clawshot"),
        "output_sha256": "a" * 64,
        "output": str(tmp_path / "synthetic-output"),
    }
    return app


def open_launch_screen(page, server):
    page.goto(server.origin + server.prefix + "#generate")
    page.wait_for_function("() => document.documentElement.dataset.ready === 'true'")
    page.get_by_role("button", name="No", exact=True).click()
    return page.locator("#launch-target")


@pytest.mark.parametrize("width", [620, 1280])
def test_play_line_refreshes_the_last_selected_launcher_profile(browser_page, tmp_path, width):
    expect = pytest.importorskip("playwright.sync_api").expect
    home = launch_profiles(tmp_path)
    before = files(home.launcher)
    page = browser_page
    page.set_viewport_size({"width": width, "height": 860})
    with running_server(launch_screen(tmp_path, home)) as server:
        line = open_launch_screen(page, server)
        expect(line).to_have_text("Launches: Default, Longshot v4.0.0")
        expect(line).to_be_visible()
        assert line.count() == 1
        assert files(home.launcher) == before
        write_json(home.data / "launcher-settings.json", {"currentProfile": "clawshot"})
        changed = files(home.launcher)
        page.evaluate("window.dispatchEvent(new Event('focus'))")
        expect(line).to_have_text("Launches: Clawshot, Longshot v4.1.0")
        assert files(home.launcher) == changed
        page.locator("[data-screen='game']").click()
        page.locator("#game-folder").fill(str(tmp_path / "not-an-installation"))
        page.locator("[data-screen='generate']").click()
        expect(line).to_have_text("Launches: unknown — Detect on Game.")
        assert files(home.launcher) == changed


@pytest.mark.parametrize("metadata", [False, True])
def test_play_line_explains_unbuilt_or_unknown_without_choosing_another_version(browser_page, tmp_path, metadata):
    expect = pytest.importorskip("playwright.sync_api").expect
    home = launch_profiles(tmp_path)
    (home.build / ("longshot-game" + home.exe.suffix)).unlink()
    (home.build / "longshot_version.txt").unlink()
    if metadata:
        write_json(home.version / "version.json", {"name": "v4.0.0"})
    before = files(home.launcher)
    with running_server(launch_screen(tmp_path, home)) as server:
        line = open_launch_screen(browser_page, server)
        label = "v4.0.0" if metadata else "version unknown"
        expect(line).to_have_text(f"Launches: Default, Longshot {label} — not ready; Detect on Game.")
        expect(line).to_be_visible()
        assert "4.1.0" not in line.inner_text()
    assert files(home.launcher) == before


def test_running_line_keeps_the_actual_started_target_when_launcher_selection_changes(browser_page, tmp_path):
    expect = pytest.importorskip("playwright.sync_api").expect
    home = launch_profiles(tmp_path)
    app = launch_screen(tmp_path, home)
    app.player.process = SimpleNamespace(poll=lambda: None)
    app.player.paths = {"launch_target": "Launches: Default, Longshot v4.0.0"}
    with running_server(app) as server:
        line = open_launch_screen(browser_page, server)
        expect(line).to_have_text("Launches: Default, Longshot v4.0.0")
        write_json(home.data / "launcher-settings.json", {"currentProfile": "clawshot"})
        changed = files(home.launcher)
        browser_page.evaluate("() => refreshLaunchTarget()")
        expect(line).to_have_text("Launches: Default, Longshot v4.0.0")
        app.player.process.poll = lambda: 0
        browser_page.evaluate("() => refreshJob()")
        expect(line).to_have_text("Launches: Clawshot, Longshot v4.1.0")
        assert files(home.launcher) == changed
