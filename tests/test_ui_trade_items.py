"""Headless proof of child-only admission, loud dependency refusal and explicit recovery."""

from test_app import synthetic_run
from test_ui import running_server
from test_ui_browser import browser_page as browser_page
from test_ui_browser import shot

from clawshot.app import Jobs
from clawshot.app.preferences import Preferences
from clawshot.app.sharing import share_settings
from clawshot.generate import Settings
from clawshot.ui.server import Application
from clawshot.world import load_spec


def test_trade_choice_admits_child_only_and_refuses_missing_gifts_until_corrected(browser_page, tmp_path):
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
        # The reading strip is a region named after the described setting, so the label alone matches two elements.
        choice = page.locator("#setting-shuffle_trade_items")
        expect(choice).to_have_accessible_name("Trade items anywhere (experimental)")
        expect(choice).to_be_disabled()
        expect(choice).to_have_value("off")
        gift = page.locator('[data-setting="shuffle"] input[value="Gift"]').locator("xpath=..")
        with page.expect_response("**/api/settings") as response:
            gift.click()
        assert response.value.status == 200, response.value.text()
        expect(choice.locator("option")).to_have_text(["Off (native trade rewards)", "Child trade items"])
        expect(choice).to_be_enabled()
        for mode in ("child", "off", "child"):
            with page.expect_response("**/api/settings") as response:
                choice.select_option(mode)
            assert response.value.status == 200, response.value.text()
            payload = response.value.json()
            assert (
                payload["settings_string"] == Settings(shuffle=("Chest", "Gift"), shuffle_trade_items=mode).to_string()
            )
            expect(page.locator("#settings-string")).to_have_value(payload["share_string"])
            expect(choice).to_have_value(mode)
            if mode == "child":
                choice.scroll_into_view_if_needed()
                page.locator('[data-setting="shuffle_trade_items"]').hover()
                description = page.locator("#description-text")
                expect(description).to_contain_text("Only the child trade chain is available")
                expect(description).to_contain_text("The adult trade chain is not available yet")
                assert len(description.inner_text()) < 400
                shot(page, "trade-items-child.png")
        courtyard = page.locator('[data-setting="skip_zelda_courtyard"]')
        courtyard.scroll_into_view_if_needed()
        courtyard.locator(".switch-control").focus()
        description = page.locator("#description-text")
        expect(description).to_contain_text("This skip is not used with Child trade items on")
        assert len(description.inner_text()) < 400
        shot(page, "child-trade-courtyard-skip-help.png")
        with page.expect_response("**/api/settings") as response:
            gift.click()
        assert response.value.status == 400, response.value.text()
        expect(page.locator("#alert")).to_contain_text("Trade items anywhere needs shuffled Chest and Gift")
        expect(choice).to_have_value("child")
        with page.expect_response("**/api/settings") as response:
            gift.click()
        assert response.value.status == 200, response.value.text()
        with page.expect_response("**/api/settings") as response:
            choice.select_option("off")
        assert response.value.status == 200, response.value.text()
        with page.expect_response("**/api/settings") as response:
            gift.click()
        assert response.value.status == 200, response.value.text()
        expect(choice).to_be_disabled()
        expect(choice).to_have_value("off")
        payload = response.value.json()
        assert payload["settings_string"] == Settings().to_string()
        expect(page.locator("#settings-string")).to_have_value(payload["share_string"])
        shot(page, "trade-items-off.png")
