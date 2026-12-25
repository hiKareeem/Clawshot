"""Optional real Chromium regressions: synthetic HTTP fixtures, no native actions or game.

Run with ``uv run --with playwright --with pytest-xdist pytest -n 2 tests/test_ui_browser.py``.
Windows uses installed Edge; elsewhere install Playwright Chromium. CLAWSHOT_CHROMIUM can pin an executable.
"""

import os
import re
import sys
from pathlib import Path

import pytest
from test_ui import running_server

playwright = pytest.importorskip("playwright.sync_api")


@pytest.fixture
def browser_page():
    with playwright.sync_playwright() as driver:
        options = {"headless": True, "args": ["--headless=new"]}
        if executable := os.environ.get("CLAWSHOT_CHROMIUM"):
            options["executable_path"] = executable
        elif sys.platform == "win32":
            options["channel"] = "msedge"
        browser = driver.chromium.launch(**options)
        page = browser.new_page(viewport={"width": 1280, "height": 860})
        try:
            yield page
        finally:
            browser.close()


def shot(page, name):
    if folder := os.environ.get("CLAWSHOT_UI_SHOTS"):
        target = Path(folder)
        target.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=target / name, full_page=True)


def test_settings_import_reveals_errors_without_scrolling_on_success(browser_page):
    from clawshot.app.sharing import share_settings

    page = browser_page
    with running_server() as server:
        page.goto(server.origin + server.prefix)
        page.wait_for_function("() => document.documentElement.dataset.ready === 'true'")
        page.get_by_role("button", name="No", exact=True).click()
        page.locator('[data-screen="settings"]').click()
        panel = page.locator(".main-panel")
        field = page.locator("#settings-string")
        apply = page.locator("#apply-string")
        alert = page.locator("#alert")

        # Reapply the same choices so no change in form height can mask a scroll jump.
        apply.scroll_into_view_if_needed()
        before = panel.evaluate("el => el.scrollTop")
        assert before == 0
        with page.expect_response("**/api/import-settings") as success:
            apply.click()
        assert success.value.status == 200
        playwright.expect(page.locator("#settings-state")).to_have_text("Settings string applied to all controls")
        assert panel.evaluate("el => el.scrollTop") == before
        playwright.expect(apply).to_be_in_viewport(ratio=1)

        for value, button, route in (
            (share_settings("CS1.!"), apply, "import-settings"),
            ("Clawshot-0.3.8:CS1.!", page.locator("#carry-string"), "carry-settings"),
        ):
            field.fill(value)
            button.scroll_into_view_if_needed()
            playwright.expect(alert).not_to_be_in_viewport()
            with page.expect_response(f"**/api/{route}") as refused:
                button.click()
            assert refused.value.status == 400
            playwright.expect(alert).to_have_text(refused.value.json()["error"])
            playwright.expect(alert).to_be_in_viewport(ratio=1)
            playwright.expect(field).to_have_value(value)
            playwright.expect(field).to_be_in_viewport(ratio=1)
            playwright.expect(field).to_have_attribute("aria-invalid", "true")
            playwright.expect(alert).not_to_contain_text("base64")
            shot(page, f"{route}-error.png")

        field.fill("`Clawshot-0.3.8:CS1`")
        apply.click()
        playwright.expect(alert).to_contain_text("Clawshot 0.3.8")
        playwright.expect(alert).to_contain_text("Use these settings in this version")
        playwright.expect(page.locator("#carry-string")).to_be_visible()


def test_preset_conflict_keeps_alert_in_view_after_report_focus(browser_page, tmp_path):
    from test_ui_presets import application

    app = application(tmp_path / "paths.json")
    app.preferences.presets.save(
        "Conflict",
        {
            "generator_version": "0.3.3",
            "values": {"shuffle": ["Shop"], "dungeon_items": "anywhere"},
            "known_options": [],
        },
    )
    page = browser_page
    with running_server(app) as server:
        page.goto(server.origin + server.prefix)
        page.wait_for_function("() => document.documentElement.dataset.ready === 'true'")
        page.get_by_role("button", name="No", exact=True).click()
        page.locator('[data-screen="settings"]').click()
        with page.expect_response("**/api/load-preset") as loaded:
            page.locator(".saved-preset-load").click()
        assert loaded.value.status == 200 and not loaded.value.json()["valid"]
        playwright.expect(page.locator("#carry-report")).to_be_focused()
        alert = page.locator("#alert")
        playwright.expect(alert).to_have_text(loaded.value.json()["error"])
        playwright.expect(alert).to_be_in_viewport(ratio=1)
        shot(page, "load-preset-error.png")


@pytest.mark.parametrize("status,playing", [("running", False), ("idle", True), ("idle", False)])
def test_missed_status_retries_backs_off_and_recovers_without_reload(browser_page, status, playing):
    page = browser_page
    with running_server() as server:
        misses = 0
        recovering = False

        def job(route):
            nonlocal misses
            if not recovering:
                misses += 1
                route.abort("failed")
            else:
                state = server.app.job_view()
                state["status"] = status
                state["play"] = {"running": playing}
                route.fulfill(json=state)

        page.clock.install(time=1_000_000)
        page.clock.pause_at(1_001_000)
        page.route("**/api/job", job)
        page.goto(server.origin + server.prefix)
        page.wait_for_function("() => document.documentElement.dataset.ready === 'true'")
        page.get_by_role("button", name="No", exact=True).click()
        warning = page.locator("#job-connection-warning")
        assert misses == 1 and warning.is_hidden()
        for delay, expected in [(1000, 2), (2000, 3), (4000, 4), (8000, 5), (15000, 6)]:
            page.clock.run_for(delay - 1)
            assert misses == expected - 1
            page.clock.run_for(1)
            page.wait_for_function(f"() => pollMisses === {min(expected, 5)}")
            assert misses == expected
            assert warning.is_visible() == (expected >= 3)
        assert "restart Clawshot" in warning.inner_text()
        shot(page, "job-disconnected.png")
        # A separate application error must survive a successful status response.
        page.evaluate("error('Synthetic action refused')")
        recovering = True
        page.clock.run_for(15000)
        page.wait_for_function("() => pollMisses === 0")
        assert warning.is_hidden()
        assert page.locator("#alert").inner_text() == "Synthetic action refused"
        assert (
            page.locator("#job-state")
            .inner_text()
            .startswith("Working locally" if status == "running" else "Your current game")
        )
        shot(page, "job-recovered.png")
        requests = []
        page.on("request", lambda request: requests.append(request.url) if request.url.endswith("/api/job") else None)
        interval = 500 if status == "running" else 1000
        page.clock.run_for(interval - 1)
        assert not requests
        if status == "running" or playing:
            with page.expect_request("**/api/job"):
                page.clock.run_for(1)
            assert len(requests) == 1
        else:
            page.clock.run_for(1000)
            page.evaluate("() => document.readyState")
            assert not requests


def test_single_missed_status_never_warns_and_next_success_resets_the_streak(browser_page):
    page = browser_page
    with running_server() as server:
        count = 0

        def job(route):
            nonlocal count
            count += 1
            if count in (1, 3):
                route.abort("failed")
            else:
                state = server.app.job_view()
                state["play"] = {"running": True}
                route.fulfill(json=state)

        page.clock.install(time=1_000_000)
        page.clock.pause_at(1_001_000)
        page.route("**/api/job", job)
        page.goto(server.origin + server.prefix)
        page.wait_for_function("() => document.documentElement.dataset.ready === 'true'")
        for expected in (2, 3, 4):
            page.clock.run_for(1000)
            page.wait_for_function(f"() => pollMisses === {1 if expected == 3 else 0}")
            assert count == expected
            assert page.locator("#job-connection-warning").is_hidden()


@pytest.mark.parametrize("screen", ["app", "tracker"])
@pytest.mark.parametrize("width", [620, 1280])
def test_project_links_are_visible_open_separately_and_never_enter_obs(browser_page, screen, width):
    page = browser_page
    page.set_viewport_size({"width": width, "height": 860})
    opened = []

    def external(route):
        opened.append((route.request.url, route.request.headers))
        route.fulfill(content_type="text/html", body="<title>Synthetic external destination</title>")

    page.context.route(re.compile(r"^https://"), external)
    with running_server() as server:
        page.goto(server.origin + server.prefix)
        page.wait_for_function("() => document.documentElement.dataset.ready === 'true'")
        page.get_by_role("button", name="No", exact=True).click()
        page.locator(f"[data-screen='{screen}']").click()
        for name, url in [
            ("GitHub", "https://github.com/hiKareeem/Clawshot"),
            ("Discord", "https://discord.gg/7R5ZXPcJqn"),
        ]:
            link = page.get_by_role("link", name=name, exact=True)
            assert link.is_visible()
            box = link.bounding_box()
            assert box and 0 <= box["x"] < box["x"] + box["width"] <= width
            with page.expect_popup() as popup:
                link.click()
            target = popup.value
            target.wait_for_load_state()
            assert target.url == url
            assert target.evaluate("() => window.opener === null")
            assert page.url == server.origin + server.prefix + "#" + screen
            target.close()
        assert [url for url, _ in opened] == [
            "https://github.com/hiKareeem/Clawshot",
            "https://discord.gg/7R5ZXPcJqn",
        ]
        assert all("referer" not in headers for _, headers in opened)
        shot(page, f"links-{screen}-{width}.png")
        page.goto(server.origin + server.prefix + "tracker.html")
        assert page.locator("a[href^='https://']").count() == 0


def test_rupee_checks_use_the_same_number_in_the_list_panel_and_accessible_name(browser_page, monkeypatch):
    from copy import deepcopy

    from test_tracker_logic_ui import area_with, check, listing

    from clawshot.generate.names import load

    page = browser_page
    catalog = load()
    areas = []
    for code, area in (("ZR", "River"), ("ZD", "Domain"), ("ZF", "Fountain")):
        rows = [
            check(name, None) | {"kind": "freestanding", "where": entry.where}
            for name, entry in catalog.items()
            if name.startswith(code + " ") and " Rupee (" in name
        ]
        areas.append(area_with("Zora's " + area, *rows))
    snap = listing(areas)
    snap["status"] = "waiting"
    with running_server() as server:
        monkeypatch.setattr(server.app.tracker.session, "snapshot", lambda: deepcopy(snap))
        page.goto(server.origin + server.prefix)
        page.wait_for_function("() => document.documentElement.dataset.ready === 'true'")
        page.get_by_role("button", name="No", exact=True).click()
        page.locator("[data-screen='checks']").click()
        for name, number in (
            ("ZR Middle South Channel Green Rupee (1308828964686406569)", 2),
            ("ZR Top Pool Green Rupee (15482102146451554097)", 1),
            ("ZF Lakebed Ring Green Rupee (5767588505352617062)", 6),
            ("ZD Grotto Blue Rupee (6454478348589065391)", 1),
        ):
            label = f"{name.rsplit(' (', 1)[0]} {number}"
            button = page.locator(f"[data-check='{name}']")
            button.hover()
            playwright.expect(button).to_have_text(label[3:])
            playwright.expect(button).to_have_accessible_name(re.compile("^" + re.escape(label + ":")))
            playwright.expect(page.locator("#description-title")).to_have_text(label)
            assert not re.search(r"\(\d+\)", button.get_attribute("title") or "")
        shot(page, "rupee-checks.png")


def test_direct_child_route_keeps_either_plain_and_explains_adult_in_details(browser_page):
    from test_tracker_age_steps import CANDLES, FLAGS, GEAR, SETTINGS, STAIRS, SWITCH
    from test_tracker_logic_inventory import seed
    from test_tracker_logic_ui import area_with, check, snapshot
    from test_tracker_state import parse

    from clawshot.patch.logic_world import logic_world
    from clawshot.tracker.logic import LogicWorld, SeedLogic

    settings, world = logic_world(SETTINGS)
    snap = snapshot()
    area = area_with("Dodongo's Cavern", *(check(n, False) for n in STAIRS))
    snap["state"]["areas"] = [area]
    saved = parse(FLAGS | {CANDLES: False, SWITCH: False, "Sequence_IsChildhood": False}, GEAR)
    SeedLogic(LogicWorld(True, None, settings, world)).annotate(snap["state"], seed(), saved)
    page = browser_page
    page.route("**/api/tracker", lambda route: route.fulfill(json=snap))
    with running_server() as server:
        page.goto(server.origin + server.prefix + "#checks")
        page.locator("#release-consent-no").click()
        page.locator("#release-consent-dialog").wait_for(state="hidden")
        age, show = page.locator("#tracker-age"), page.locator("#tracker-show")
        row = page.locator(f'[data-check="{STAIRS[0]}"]')
        age.select_option("either")
        show.select_option("logic")
        for chest in STAIRS:
            button = page.locator(f'[data-check="{chest}"]')
            playwright.expect(button).to_be_visible()
            playwright.expect(button.locator(".tracker-age-step")).to_have_count(0)
            playwright.expect(button).not_to_have_accessible_name(re.compile("First, as"))
        shot(page, "age-either.png")
        row.hover()
        page.keyboard.press("F1")
        text = (
            "One route to collect it as adult — First, as child: light the candles in Dodongo's Cavern "
            "and press the switch to open the staircase room."
        )
        route = page.locator("#check-details dd").filter(has_text=text)
        playwright.expect(route).to_be_in_viewport(ratio=1)
        shot(page, "age-either-details.png")
        page.keyboard.press("Escape")
        for choice in ("adult", "save"):
            age.select_option(choice)
            playwright.expect(row).to_be_hidden()
        for choice in ("open", "all"):
            show.select_option(choice)
            playwright.expect(row).to_be_visible()
            playwright.expect(row).to_have_class(re.compile("tracker-check-out-of-logic"))
        # The pointer may still be over the original spot after the filters reflow.
        row.focus()
        page.keyboard.press("F1")
        playwright.expect(route).to_be_in_viewport(ratio=1)
        shot(page, "age-adult.png")


def test_closed_shelf_explains_only_the_selected_ages_unmet_release(browser_page):
    from test_tracker_logic_ui import check, snapshot
    from test_tracker_stock import closed_world

    from clawshot.tracker.logic import _stock_hint, _stock_rules
    from clawshot.world import Search

    page = browser_page
    world = closed_world()
    entry = check("KF Shop Item 1", None, (False, False, False))
    entry["label"] = "Kokiri Shop Top Far-Left Shelf"
    entry["kind"] = "shop"
    entry["stock_release"] = _stock_hint(entry, Search(world), *_stock_rules(world)[entry["id"]])
    snap = snapshot()
    snap["state"]["areas"] = [
        {
            "name": "Kokiri Forest",
            "collected": 0,
            "total": 1,
            "unknown": 1,
            "checks": [entry],
            "in_logic": dict.fromkeys(("child", "adult", "either"), 0),
        }
    ]
    page.route("**/api/tracker", lambda route: route.fulfill(json=snap))
    with running_server() as server:
        page.goto(server.origin + server.prefix)
        page.wait_for_function("() => document.documentElement.dataset.ready === 'true'")
        page.get_by_role("button", name="No", exact=True).click()
        page.locator("[data-screen='checks']").click()
        page.locator("#tracker-age").select_option("child")
        page.locator("[data-check='KF Shop Item 1']").hover()
        page.keyboard.press("F1")
        details = page.locator("#check-details")
        playwright.expect(details).to_contain_text("Opens after Mido lets you past.")
        assert "Showed Mido Sword" not in details.inner_text()
        assert "is_adult" not in details.inner_text()
        shot(page, "shelf-child-release.png")
        page.locator("#tracker-age").select_option("adult")
        page.locator("[data-check='KF Shop Item 1']").hover()
        playwright.expect(details).not_to_contain_text("Shelf release")
        shot(page, "shelf-adult-route.png")


def test_closed_groups_report_imported_choices_and_reveal_invalid_edits(browser_page, tmp_path):
    from clawshot.app.preferences import Preferences
    from clawshot.ui.server import Application

    page = browser_page
    with running_server(Application(preferences=Preferences(tmp_path / "paths.json"))) as server:
        page.goto(server.origin + server.prefix + "#settings")
        page.get_by_role("button", name="No", exact=True).click()
        playwright.expect(page.locator("#release-consent-dialog")).to_be_hidden()
        inventory = page.locator('[data-fold="Starting inventory"] > summary')
        hearts = page.locator("#setting-starting_hearts")
        playwright.expect(hearts).to_be_hidden()
        inventory.press("Enter")
        with page.expect_response("**/api/settings") as edit:
            hearts.fill("2")
        assert edit.value.ok, edit.value.json()
        playwright.expect(inventory).to_contain_text("2 extra hearts")
        recipe = page.locator("#settings-string").input_value()
        page.locator("[data-preset=recommended]").click()
        playwright.expect(inventory).to_contain_text("No extras")
        page.locator("#settings-string").fill(recipe)
        page.locator("#apply-string").click()
        playwright.expect(inventory).to_contain_text("2 extra hearts")
        playwright.expect(hearts).to_be_hidden()
        inventory.click()
        hearts.fill("18")
        inventory.click()
        playwright.expect(page.locator("#alert")).to_contain_text("a whole number from 0 to 17")
        playwright.expect(hearts).to_be_in_viewport()
        playwright.expect(page.locator("#start-job")).to_be_disabled()
        hearts.fill("1")
        playwright.expect(page.locator("#alert")).to_be_hidden()
        inventory.click()
        playwright.expect(hearts).to_be_hidden()
        playwright.expect(inventory).to_contain_text("1 extra heart")


def test_empty_tracker_and_checks_link_to_setup_without_offering_mark_actions(browser_page):
    page = browser_page
    with running_server() as server:
        page.goto(server.origin + server.prefix + "#tracker")
        page.locator("#release-consent-no").click()
        playwright.expect(page.locator("#no-seed")).to_be_visible()
        page.locator(".tracker-jumps [data-pref=tracking]").click()
        playwright.expect(page.locator("#tracker-seed")).to_be_visible()
        playwright.expect(page.locator("#tracker-obs-url")).to_be_hidden()
        page.locator(".preferences [data-pref=startup]").click()
        playwright.expect(page.locator("#tracker-reopen")).to_be_enabled()
        page.locator("[data-screen=checks]").click()
        playwright.expect(page.locator("#no-seed")).to_be_visible()
        playwright.expect(page.get_by_text("Clear my marks", exact=True)).to_be_hidden()
        page.locator("#no-seed [data-next=seeds]").click()
        playwright.expect(page.locator("#refresh-seeds")).to_be_visible()


@pytest.mark.parametrize(
    "saved, reopen, destination", [(False, False, "app"), (True, False, "settings"), (True, True, "tracker")]
)
def test_start_destination_and_game_light(browser_page, saved, reopen, destination):
    page = browser_page
    with running_server() as server:

        def schema(route):
            data = server.app.call("GET", "schema", {})
            if saved:
                data["paths"]["dump"] = "Practice.nup"
            if reopen:
                data["tracker_preferences"].update(reopen=True, selection={"seed": "Practice", "slot": None})
            route.fulfill(json=data)

        page.route("**/api/schema", schema)
        dump = {"path": "Practice.nup", "version": "1.1.1", "build": "example", "kind": "nup"}
        page.route("**/api/detect", lambda route: route.fulfill(json={"dump": dump}))
        page.goto(server.origin + server.prefix)
        page.locator("#release-consent-no").click()
        playwright.expect(page.locator(f"[data-screen={destination}]")).to_have_attribute("aria-current", "page")
        light = page.locator("#game-light")
        playwright.expect(light).to_have_text("Game verified" if saved else "Set up game")
        light.click()
        page.locator("#dump").fill("Moved.nup")
        playwright.expect(light).to_have_text("Check game files")
        page.locator("#go-settings").click()
        playwright.expect(page.locator("#settings-string")).to_be_visible()


def test_moved_dump_offers_game_files_but_keeps_saved_seeds_available(browser_page, tmp_path):
    page = browser_page
    with running_server() as server:
        from clawshot.app.preferences import Preferences

        server.app.preferences = Preferences(tmp_path / "paths.json")
        server.app.preferences.remember("dump", str(tmp_path / "moved.nup"))
        page.goto(server.origin + server.prefix)
        page.get_by_role("button", name="No", exact=True).click()
        playwright.expect(page.locator("#release-consent-dialog")).to_be_hidden()
        page.locator("[data-screen=app]").focus()
        page.keyboard.press("Tab")
        playwright.expect(page.locator("#game-light")).to_be_focused()
        page.keyboard.press("Enter")
        playwright.expect(page.locator("#dump-status")).to_contain_text("Not found")
        page.locator("[data-screen=settings]").click()
        playwright.expect(page.locator("#files-reason")).to_contain_text("moved.nup")
        page.locator("#start-job").click()
        playwright.expect(page.locator("#dump")).to_be_focused()
        page.locator("[data-screen=seeds]").click()
        playwright.expect(page.locator("#files-reason")).to_contain_text("Only making a new seed")
        page.locator("#files-notice button").click()
        playwright.expect(page.locator("#check-dump")).to_be_visible()


def test_preset_focus_does_not_steal_the_first_heart_click(browser_page, tmp_path):
    from clawshot.app.preferences import Preferences
    from clawshot.ui.server import Application

    page = browser_page
    page.set_viewport_size({"width": 1440, "height": 1000})
    app = Application(preferences=Preferences(tmp_path / "paths.json"))
    name = "Weekend challenge " * 4 + "final"
    app.call("POST", "save-preset", {"name": name, "values": {"starting_hearts": 3}})
    with running_server(app) as server:
        page.goto(server.origin + server.prefix + "#settings")
        page.locator("#release-consent-no").click()
        row = page.locator(".saved-preset")
        with page.expect_response("**/api/load-preset") as loaded:
            row.locator(".saved-preset-load").click()
        assert loaded.value.ok
        hearts = page.locator("#setting-starting_hearts")
        playwright.expect(hearts).to_have_value("3")
        inventory = page.locator('[data-fold="Starting inventory"] > summary')
        # The fold is also near the scroll limit. Isolate the mouse transition under test.
        inventory.press("Enter")
        increase = page.get_by_role("button", name="Increase Extra starting hearts")
        playwright.expect(increase).to_be_visible()
        overwrite = row.get_by_role("button", name=re.compile("^Overwrite preset"))
        overwrite.click()
        with page.expect_response("**/api/save-preset") as saved:
            page.locator("#preset-confirm-yes").click()
        assert saved.value.ok
        playwright.expect(overwrite).to_be_focused()

        # Scroll without changing focus. A locator click could scroll again or retry a moving target.
        panel = page.locator(".main-panel")
        panel.evaluate("el => el.scrollTop = el.scrollHeight")
        playwright.expect(increase).to_be_in_viewport(ratio=1)
        box = increase.bounding_box()
        page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
        playwright.expect(page.locator("#description-title")).to_have_text(name)
        requests = []

        def record_edit(request):
            if request.url.endswith("/api/settings"):
                requests.append(request.post_data_json["values"]["starting_hearts"])

        page.on("request", record_edit)
        page.mouse.down()
        page.mouse.up()
        assert hearts.input_value() == "4", requests
        playwright.expect(inventory).to_contain_text("4 extra hearts")
        assert requests == [4]


def test_reading_strip_keeps_end_of_list_steady_across_help_lengths(browser_page, tmp_path):
    from copy import deepcopy

    from clawshot.app.preferences import Preferences
    from clawshot.ui.server import Application

    page = browser_page
    with running_server(Application(preferences=Preferences(tmp_path / "paths.json"))) as server:
        data = deepcopy(server.app.call("GET", "schema", {}))
        fields = {row["key"]: row for row in data["schema"]}
        fields["starting_hearts"].update(help="Short hint.", note="")
        fields["starting_full_wallet"].update(
            label="Start with enough rupees to fill the first wallet", help="Longer wallet hint. " * 20, note=""
        )
        page.route("**/api/schema", lambda route: route.fulfill(json=data))
        page.goto(server.origin + server.prefix + "#settings")
        page.locator("#release-consent-no").click()
        page.locator('[data-fold="Starting inventory"] > summary').click()
        plus = page.get_by_role("button", name="Increase Extra starting hearts")
        wallet = page.locator('[data-setting="starting_full_wallet"] [role="switch"]')
        strip = page.locator("#description")
        hint = page.locator("#description-text")
        for width, height in ((1440, 1000), (1280, 720), (620, 720)):
            page.set_viewport_size({"width": width, "height": height})
            for expanded in (False, True):
                plus.focus()
                if expanded:
                    page.keyboard.press("F1")
                    plus.focus()
                panel = page.locator("html" if width <= 700 else ".main-panel")
                panel.evaluate("el => el.scrollTop = el.scrollHeight")
                assert panel.evaluate("el => el.scrollTop > 0 && el.scrollHeight - el.clientHeight - el.scrollTop < 1")
                short = hint.bounding_box()["height"]
                reserved = strip.bounding_box()["height"]
                position = plus.bounding_box()["y"]
                page.keyboard.press("Tab")
                playwright.expect(wallet).to_be_focused()
                if not expanded:
                    assert hint.bounding_box()["height"] == pytest.approx(2 * short, abs=1)
                assert strip.bounding_box()["height"] == reserved
                assert plus.bounding_box()["y"] == position
                page.keyboard.press("Shift+Tab")
                playwright.expect(plus).to_be_focused()
                assert strip.bounding_box()["height"] == reserved
                assert plus.bounding_box()["y"] == position
                if expanded:
                    page.keyboard.press("Escape")


def test_reading_strip_keeps_help_and_correction_at_the_keyboard_target(browser_page, tmp_path):
    from copy import deepcopy

    from clawshot.app.preferences import Preferences
    from clawshot.ui.server import Application

    page = browser_page
    page.set_viewport_size({"width": 1280, "height": 720})
    expect = playwright.expect
    with running_server(Application(preferences=Preferences(tmp_path / "paths.json"))) as server:
        long_help = "Read this example to the end. " * 120 + "Last line of the example."

        data = deepcopy(server.app.call("GET", "schema", {}))
        shuffle = next(row for row in data["schema"] if row["key"] == "shuffle")
        boss = next(choice for choice in shuffle["options"] if choice["value"] == "BossHeart")
        boss["help"] = long_help
        fee = next(row for row in data["schema"] if row["key"] == "scrub_price")
        fee["note"] = "Applies to every offer."
        reason = data["inactive"]["scrub_price"]
        page.route("**/api/schema", lambda route: route.fulfill(json=data))
        page.goto(server.origin + server.prefix + "#settings")
        page.locator("#release-consent-no").click()
        expect(page.locator("#release-consent-dialog")).to_be_hidden()
        keyboard = page.keyboard
        keyboard.press("e")
        expect(page.locator("#seeds")).to_be_visible()
        keyboard.press("q")
        keyboard.press("ArrowDown")
        expect(page.locator("#seed")).to_be_focused()
        expect(page.locator("#start-job")).to_be_in_viewport(ratio=1)
        card = page.locator('.shuffle-card:has(input[value="BossHeart"])')
        card.focus()
        keyboard.press("F1")
        panel = page.locator("#description")
        expect(panel).to_be_focused()
        expect(panel.locator("#description-text")).to_have_text(long_help)
        assert panel.evaluate("el => el.scrollHeight > el.clientHeight")
        heading = panel.locator("#description-title")
        expect(heading).to_have_text("Boss heart containers · Shuffled")
        keyboard.press("End")
        page.wait_for_function(
            "() => { const p = document.getElementById('description'); "
            "return p.scrollTop + p.clientHeight >= p.scrollHeight - 1; }"
        )
        expect(heading).to_be_in_viewport(ratio=1)
        shot(page, "synthetic-long-help.png")
        keyboard.press("Escape")
        keyboard.press("Enter")
        keyboard.press("F1")
        expect(heading).to_have_text("Boss heart containers · Vanilla")
        keyboard.press("Escape")
        expect(card).to_be_focused()
        tab = page.locator("[data-screen=settings]")
        tab.focus()
        keyboard.press("F1")
        expect(panel).to_be_focused()
        keyboard.press("Escape")
        expect(tab).to_be_focused()
        fee = page.locator('[data-setting="scrub_price"]')
        fee.focus()
        expect(fee).to_contain_text(reason)
        expect(fee).to_contain_text("Applies to every offer.")
        page.locator("#read-more").click()
        expect(panel).to_contain_text("Applies to every offer.")
        expect(panel).to_contain_text(reason)
        keyboard.press("Escape")
        expect(fee).to_be_focused()
        page.locator('[data-fold="Starting inventory"] > summary').press("Enter")
        hearts = page.locator("#setting-starting_hearts")
        hearts.fill("18")
        keyboard.press("F1")
        expect(page.locator("#alert")).to_contain_text("a whole number from 0 to 17")
        expect(heading).to_have_text("Extra starting hearts · 18")
        expect(page.locator("#read-more")).to_have_attribute("aria-expanded", "true")
        expect(page.locator("#alert")).to_be_in_viewport(ratio=1)
        expect(hearts).to_be_in_viewport(ratio=1)
        keyboard.press("Escape")
        expect(hearts).to_be_focused()
        keyboard.press("ControlOrMeta+a")
        keyboard.type("2")
        expect(page.locator("#alert")).to_be_hidden()


def test_tracker_fits_keys_and_inventory_beside_each_other_and_wraps_warnings(browser_page):
    from test_tracker_logic_ui import snapshot

    page = browser_page
    snap = snapshot()
    snap["state"]["dungeons"] = [{"name": "Gerudo Training Ground", "small_keys": {"held": 2, "total": 9}}]
    warning = "The save folder moved. Choose its new location. " + "folder/" * 70
    snap["state"]["warnings"] = [warning]
    page.route("**/api/tracker", lambda route: route.fulfill(json=snap))
    with running_server() as server:
        page.goto(server.origin + server.prefix + "#tracker")
        page.locator("#release-consent-no").click()
        playwright.expect(page.locator("#release-consent-dialog")).to_be_hidden()
        notice = page.locator("#tracker-root .tracker-warnings")
        playwright.expect(notice).to_have_text(warning)
        for width in (1280, 1100, 1099):
            page.set_viewport_size({"width": width, "height": 720})
            table = page.locator(".tracker-dungeons").bounding_box()
            item = page.locator(".tracker-cell").first.bounding_box()
            assert notice.evaluate("el => el.scrollWidth <= el.clientWidth && el.scrollHeight <= el.clientHeight")
            if width >= 1100:
                assert table["x"] + table["width"] <= item["x"]
            else:
                assert table["y"] + table["height"] <= item["y"]


def test_checks_keep_two_area_columns_and_return_focus_from_details(browser_page):
    from test_tracker_logic_ui import snapshot

    page = browser_page
    snap = snapshot()
    for name in ("Hill", "Orchard", "Gate", "River"):
        snap["state"]["areas"].append({"name": name, "checks": [{"id": name, "label": name, "collected": False}]})
    page.route("**/api/tracker", lambda route: route.fulfill(json=snap))
    with running_server() as server:
        page.goto(server.origin + server.prefix + "#checks")
        page.locator("#release-consent-no").click()
        page.locator("#release-consent-dialog").wait_for(state="hidden")
        row = page.locator("[data-check='Child Chest']").first
        details = page.locator("#check-details")
        for width in (1280, 1200, 1920):
            page.set_viewport_size({"width": width, "height": 720})
            row.focus()
            playwright.expect(details).to_be_hidden()
            for opened in (False, True):
                if opened:
                    page.keyboard.press("F1")
                    playwright.expect(details).to_be_visible()
                    playwright.expect(details).to_contain_text("Field")
                    areas = page.locator("#checks .tracker-areas").bounding_box()
                    assert details.bounding_box()["x"] >= areas["x"] + areas["width"]
                columns = page.locator(".tracker-area-head").evaluate_all(
                    "rows => new Set(rows.map(row => Math.round(row.getBoundingClientRect().left))).size"
                )
                assert columns == 2
            page.keyboard.press("Escape")
            playwright.expect(row).to_be_focused()


@pytest.fixture
def adult_check_details(browser_page):
    from test_tracker_logic_ui import snapshot

    page = browser_page
    page.set_viewport_size({"width": 1280, "height": 720})
    snap = snapshot()
    page.route("**/api/tracker", lambda route: route.fulfill(json=snap))
    page.route("**/api/tracker-mark", lambda route: route.fulfill(json=snap))
    with running_server() as server:
        page.goto(server.origin + server.prefix + "#checks")
        page.locator("#release-consent-no").click()
        page.locator("#release-consent-dialog").wait_for(state="hidden")
        adult = page.locator("[data-check='Adult Chest']")
        adult.wait_for()
        page.mouse.move(492, 287)  # The second area moves under this point when the side panel opens.
        adult.focus()
        page.keyboard.press("F1")
        playwright.expect(page.locator("#description")).to_be_focused()
        yield page


@pytest.mark.parametrize("hover_shop", [False, True], ids=["parked", "hover-shop"])
def test_check_details_keep_the_keyboard_mark_target(adult_check_details, hover_shop):
    page = adult_check_details
    if hover_shop:
        page.locator("[data-check='Shop Item']").hover()
    page.evaluate("() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(() => done())))")
    playwright.expect(page.locator("#description-title")).to_have_text("Adult Chest")
    playwright.expect(page.locator("#check-details")).to_contain_text("Field")
    shot(page, "reading-hover.png" if hover_shop else "reading-parked.png")
    page.keyboard.press("Escape")
    playwright.expect(page.locator("[data-check='Adult Chest']")).to_be_focused()
    playwright.expect(page.locator("#description-title")).to_have_text("Adult Chest")
    with page.expect_request("**/api/tracker-mark") as mark:
        page.keyboard.press("Enter")
    assert mark.value.post_data_json == {"check": "Adult Chest", "marked": True}


def test_open_details_follow_deliberate_keyboard_focus_and_mark(adult_check_details):
    page = adult_check_details
    title = page.locator("#description-title")
    details = page.locator("#check-details")
    shop = page.locator("[data-check='Shop Item']")
    playwright.expect(title).to_have_text("Adult Chest")
    page.keyboard.press("Shift+Tab")
    playwright.expect(page.locator("[data-check='Far Chest']")).to_be_focused()
    playwright.expect(title).to_have_text("Far Chest")
    playwright.expect(details).to_contain_text("Lake")
    page.keyboard.press("ArrowUp")
    page.keyboard.press("ArrowUp")
    playwright.expect(shop).to_be_focused()
    playwright.expect(title).to_have_text("Shop Item")
    playwright.expect(details).to_be_visible()
    playwright.expect(details).to_contain_text("Click to undo your mark")
    shot(page, "reading-keyboard.png")
    with page.expect_request("**/api/tracker-mark") as mark:
        page.keyboard.press("Enter")
    assert mark.value.post_data_json == {"check": "Shop Item", "marked": False}
    page.locator("#description").focus()
    page.keyboard.press("Escape")
    playwright.expect(shop).to_be_focused()


def test_checks_restore_the_filter_and_clear_details_of_hidden_rows(browser_page):
    from test_tracker_logic_ui import snapshot

    page = browser_page
    snap = snapshot()
    snap["state"]["areas"][0]["checks"][0]["where"] = "Beside the tree."
    page.route("**/api/tracker", lambda route: route.fulfill(json=snap))
    with running_server() as server:
        page.goto(server.origin + server.prefix + "#checks")
        page.locator("#release-consent-no").click()
        page.locator("#release-consent-dialog").wait_for(state="hidden")
        child = page.locator("[data-check='Child Chest']")
        age = page.locator("#tracker-age")
        title = page.locator("#description-title")
        text = page.locator("#description-text")
        details = page.locator("#check-details")
        child.focus()
        age.focus()
        page.keyboard.press("F1")
        playwright.expect(details).to_be_visible()
        page.keyboard.press("Escape")
        playwright.expect(age).to_be_focused()
        for action in ("fold", "filter"):
            child.focus()
            playwright.expect(title).to_have_text("Child Chest")
            playwright.expect(text).to_have_text("Beside the tree.")
            if action == "fold":
                page.get_by_role("button", name="Collapse all").click()
            else:
                age.select_option("adult")
                page.locator("#tracker-show").select_option("logic")
            playwright.expect(child).to_be_hidden()
            playwright.expect(title).to_have_text("Checks")
            playwright.expect(text).not_to_contain_text("Beside the tree.")
            playwright.expect(details).to_be_empty()
            shot(page, f"hidden-{action}.png")
            if action == "fold":
                page.get_by_role("button", name="Expand all").click()


def test_fishing_setting_has_recommended_default_defaults_reset_and_player_help(browser_page):
    page = browser_page
    with running_server() as server:
        page.goto(server.origin + server.prefix + "#settings")
        page.wait_for_function("() => document.documentElement.dataset.ready === 'true'")
        page.get_by_role("button", name="No", exact=True).click()
        fishing = page.locator("#setting-fishing_prize_any_size")
        playwright.expect(fishing).to_be_checked()
        page.locator('[data-setting="fishing_prize_any_size"]').hover()
        page.keyboard.press("F1")
        playwright.expect(page.locator("#description-text")).to_contain_text("normal lure")
        playwright.expect(page.locator("#description-text")).to_contain_text(
            "Small catches at both ages and adult repeat were played. "
            "The child repeat and reloading were not confirmed. "
            "The new English intro has not been tried in game."
        )
        shot(page, "fishing-any-size-app.png")
        page.keyboard.press("Escape")
        page.locator("[data-preset=defaults]").click()
        playwright.expect(fishing).not_to_be_checked()
        page.locator("[data-preset=recommended]").click()
        playwright.expect(fishing).to_be_checked()
    root = Path(__file__).resolve().parents[1]
    page.goto((root / "site/help.html").as_uri() + "#fishing")
    playwright.expect(page.locator("#fishing + p")).to_contain_text("Sinking-lure catches do not qualify")
    playwright.expect(page.locator("#fishing + p + p")).to_contain_text(
        "Small catches at both ages and adult repeat rewards were played on Longshot 4.1.0. "
        "The record sizes stayed the same. "
        "The child repeat and reloading were not confirmed. "
        "The new English intro has not been tried in game."
    )
    shot(page, "fishing-any-size-help.png")
    page.goto((root / "site/shuffle.html").as_uri() + "#world")
    playwright.expect(page.locator("#world")).to_contain_text("Fishing prizes from any fish")
    shot(page, "fishing-any-size-site-settings.png")
