"""Headless Checks surface: generated Fortress aliases, real tracker projection, invented seed only."""

import pytest
from test_fortress_names import (
    CHEST,
    FORTRESS,
    FORTRESS_NAMES,
    KEY,
    RING,
    TRACKER_AREAS,
    fortress_seed,
    write_seed,
)
from test_tracker_logic_ui import snapshot
from test_ui import running_server
from test_ui_browser import browser_page as browser_page
from test_ui_browser import playwright, shot

from clawshot.generate import spoiler
from clawshot.tracker import build_state, load_seed


@pytest.mark.parametrize("width", [620, 1280])
def test_new_fortress_names_are_visible_in_checks_and_item_details(browser_page, tmp_path, width):
    seed = load_seed(write_seed(tmp_path / "invented", spoiler(fortress_seed())))
    response = snapshot(available=False)
    state = build_state(seed, None, show_locations=True)
    state["logic"] = response["state"]["logic"]
    response["state"] = state
    page = browser_page
    page.set_viewport_size({"width": width, "height": 1000})
    page.route("**/api/tracker", lambda route: route.fulfill(json=response))
    with running_server() as server:
        page.goto(server.origin + server.prefix)
        page.wait_for_function("() => document.documentElement.dataset.ready === 'true'")
        page.get_by_role("button", name="No", exact=True).click()
        page.locator("[data-screen='checks']").click()
        row = page.locator(f"[data-check='{CHEST}']")
        playwright.expect(row).to_be_visible()
        row.hover()
        playwright.expect(page.locator("#check-details")).to_contain_text(FORTRESS_NAMES[RING])
        words = page.locator("body").inner_text()
        assert FORTRESS in words and "Thieves Hideout" not in words
        assert all(name in words for name in TRACKER_AREAS.values())
        assert FORTRESS_NAMES[KEY] in words and FORTRESS_NAMES[RING] in words
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        shot(page, f"{width}-fortress-names.png")
