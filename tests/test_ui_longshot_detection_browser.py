"""Headless Game-page checks against invented Launcher 2 trees; never start native programs."""

import json

import pytest
from test_pack_longshot4 import launcher4, put, write_json
from test_ui import running_server
from test_ui_browser import browser_page as browser_page
from test_ui_browser import shot


@pytest.mark.parametrize("width", [620, 1280])
@pytest.mark.parametrize("built", [False, True])
def test_game_page_shows_profile_version_or_checked_and_alternative_folders(browser_page, tmp_path, width, built):
    home = launcher4(tmp_path)
    chosen = home.data / "versions/profile-choice"
    put(chosen / home.exe.name)
    if built:
        put(chosen / "builds/default" / ("longshot-game" + home.exe.suffix))
        put(chosen / "builds/default/longshot_version.txt", b"version=v4.0.1\n")
        (home.build / ("longshot-game" + home.exe.suffix)).unlink()
    player = json.loads((home.player / "profile.json").read_text())
    player["version"] = chosen.name
    write_json(home.player / "profile.json", player)
    page = browser_page
    page.set_viewport_size({"width": width, "height": 860})
    with running_server() as server:
        page.goto(server.origin + server.prefix)
        page.wait_for_function("() => document.documentElement.dataset.ready === 'true'")
        page.get_by_role("button", name="No", exact=True).click()
        page.locator("[data-screen='game']").click()
        page.locator("#game-folder").fill(str(home.launcher))
        page.locator("#check-game").click()
        status = page.locator("#game-status")
        expected = "Longshot v4.0.1" if built else "Clawshot looked at " + str(chosen)
        playwright = pytest.importorskip("playwright.sync_api")
        playwright.expect(status).to_contain_text(expected)
        text = status.inner_text()
        if built:
            assert "Longshot 4 profile saves" in text and "not built yet" not in text
            assert "good" in status.get_attribute("class")
        else:
            assert "not built yet" in text and "A built game was found in " + str(home.version) in text
            assert "choose that version for your current profile" in text
            assert "bad" in status.get_attribute("class")
        assert "synthetic-receipt" not in text and "own-game.nup" not in text
        assert status.is_visible()
        assert status.evaluate("node => node.scrollWidth <= node.clientWidth + 1")
        shot(page, f"longshot-{'built' if built else 'not-built'}-{width}.png")
