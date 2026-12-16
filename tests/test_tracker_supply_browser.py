"""Headless visual proof of the real Checks panel with synthetic supply snapshots; no game or real seed."""

import pytest
from test_tracker_supply_words import supply_snapshot
from test_ui import running_server
from test_ui_browser import browser_page as browser_page
from test_ui_browser import playwright, shot


@pytest.mark.parametrize(
    ("contents", "item", "filename", "bottle", "supply"),
    [
        (("Empty",), "Blue Fire", "blue-fire-bottle.png", "yes", "the Ice Cavern's map room"),
        (("Letter",), "Blue Fire", "blue-fire-letter-only.png", "no", "the Ice Cavern's map room"),
        (("Empty",), "Bugs", "bugs-bottle.png", "yes", "Zora's River"),
    ],
)
@pytest.mark.parametrize("width", [620, 1280])
def test_supply_panel_uses_player_words(browser_page, contents, item, filename, bottle, supply, width):
    page = browser_page
    page.set_viewport_size({"width": width, "height": 1000})
    snap, name = supply_snapshot(contents, item=item)
    page.route("**/api/tracker", lambda route: route.fulfill(json=snap))
    with running_server() as server:
        page.goto(server.origin + server.prefix)
        page.wait_for_function("() => document.documentElement.dataset.ready === 'true'")
        page.get_by_role("button", name="No", exact=True).click()
        page.locator("[data-screen='checks']").click()
        age = snap["state"]["logic"]["save_age"]
        page.locator("#tracker-age").select_option(age)
        page.locator(f"[data-check='{name}']").hover()
        page.locator("#read-more").click()
        details = page.locator("#check-details")
        playwright.expect(details).to_be_visible()
        playwright.expect(details).to_contain_text(f"Need {item} carried in a bottle. Bottle available: {bottle}")
        playwright.expect(details).to_contain_text(f"collect in {supply}, as {age}")
        words = details.inner_text()
        assert not any(internal in words for internal in ("Deliver Letter", "Rutos", "Region", "has bottle"))
        assert ("Deliver Ruto's Letter to King Zora to free its bottle" in words) is (bottle == "no")
        assert page.locator(f"[data-check='{name}'] .tracker-state-needs-supplies").count() == 1
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        shot(page, f"{width}-{filename}")
