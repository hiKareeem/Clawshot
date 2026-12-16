"""The trade hold is visible as a refusal, never as a selectable shuffle."""

from test_app import synthetic_run
from test_app_carryover import encoded
from test_ui import running_server
from test_ui_browser import browser_page as browser_page
from test_ui_browser import shot

from clawshot.app import Jobs
from clawshot.app.preferences import Preferences
from clawshot.app.sharing import share_settings
from clawshot.generate import Settings
from clawshot.ui.server import Application
from clawshot.world import load_spec


def test_trade_choice_is_absent_and_a_private_recipe_is_refused(browser_page, tmp_path):
    from playwright.sync_api import expect

    page = browser_page
    app = Application(Jobs(synthetic_run), spec=load_spec(), preferences=Preferences(tmp_path / "paths.json"))
    with running_server(app) as server:
        page.goto(server.origin + server.prefix)
        page.wait_for_function("() => document.documentElement.dataset.ready === 'true'")
        page.get_by_role("button", name="No", exact=True).click()
        page.locator('[data-screen="settings"]').click()
        page.locator("#settings-string").fill(share_settings(Settings().to_string()))
        with page.expect_response("**/api/import-settings") as initial:
            page.locator("#apply-string").click()
        assert initial.value.status == 200, initial.value.text()
        choice = page.locator('[data-setting="shuffle_trade_items"]')
        expect(choice).to_have_count(0)
        gift = page.locator('[data-setting="shuffle"] input[value="Gift"]').locator("xpath=..")
        with page.expect_response("**/api/settings") as response:
            gift.click()
        assert response.value.status == 200, response.value.text()
        expect(choice).to_have_count(0)
        expect(page.locator("#settings-string")).to_have_value(response.value.json()["share_string"])
        private = encoded({"shuffle": ["Chest", "Gift"], "shuffle_trade_items": "child"}, "0.3.11")
        page.locator("#settings-string").fill(private)
        with page.expect_response("**/api/carry-settings") as refused:
            page.locator("#carry-string").click()
        assert refused.value.status == 400
        expect(page.locator("#alert")).to_contain_text("Trade items anywhere is not available in this version")
        expect(page.locator("#settings-string")).to_have_value(private)
        expect(choice).to_have_count(0)
        shot(page, "trade-held.png")
