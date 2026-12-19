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
        expect(courtyard).to_have_attribute("aria-disabled", "true")
        expect(courtyard.locator(".switch-control")).to_have_attribute("tabindex", "-1")
        expect(courtyard.locator("button", has_text="On")).to_be_disabled()
        expect(courtyard.locator(".field-notice")).to_contain_text("Child trade items is on")
        expect(page.locator("#carry-courtyard")).to_have_count(0)
        courtyard.focus()
        expect(page.locator("#description-note")).to_contain_text("Child trade items is on")
        page.keyboard.press("F1")
        description = page.locator("#description-text")
        expect(description).to_contain_text("This skip is not used with Child trade items on")
        assert len(description.inner_text()) < 400
        shot(page, "child-trade-courtyard-skip-help.png")
        page.keyboard.press("Escape")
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


def test_courtyard_skip_is_preserved_but_explained_on_string_and_preset_load(browser_page, tmp_path):
    from playwright.sync_api import expect

    page = browser_page
    app = Application(Jobs(synthetic_run), spec=load_spec(), preferences=Preferences(tmp_path / "paths.json"))
    both = Settings(shuffle=("Chest", "Gift"), shuffle_trade_items="child", skip_zelda_courtyard=True)
    app.call("POST", "save-preset", {"name": "Courtyard", "values": both.as_dict()})
    shared = share_settings(both.to_string())
    with running_server(app) as server:
        page.goto(server.origin + server.prefix)
        page.wait_for_function("() => document.documentElement.dataset.ready === 'true'")
        page.get_by_role("button", name="No", exact=True).click()
        page.locator('[data-screen="settings"]').click()
        field = page.locator('[data-setting="skip_zelda_courtyard"]')
        toggle = field.get_by_role("switch")
        trade = page.locator("#setting-shuffle_trade_items")
        report = page.locator("#carry-report")
        text = page.locator("#settings-string")
        # Do not dismiss between loads: the heading and reason must belong to the latest request.
        for route, button, heading in (
            ("import-settings", "#apply-string", "Settings note"),
            ("carry-settings", "#carry-string", "Settings carried over"),
            ("shared-seed", "#apply-shared", "Settings note"),
            ("load-preset", ".saved-preset-load", "Settings note"),
        ):
            if route == "import-settings":
                text.fill(shared)
            elif route == "carry-settings":
                text.fill(share_settings(both.to_string(), "0.3.14"))
            elif route == "shared-seed":
                page.locator("#enter-shared").click()
                page.locator("#shared-number").fill("42")
                page.locator("#shared-settings").fill(shared)
            with page.expect_response(f"**/api/{route}") as response:
                page.locator(button).click()
            assert response.value.status == 200, response.value.text()
            data = response.value.json()
            if route == "shared-seed":
                expect(page.locator("#shared-dialog")).to_be_hidden()
                expect(page.locator("#seed")).to_have_value("42")
            if route in ("carry-settings", "load-preset"):
                expect(report).to_be_focused()
            if route == "carry-settings":
                expect(text).to_have_value(data["share_string"])
            else:
                assert data["settings_string"] == both.to_string()
                expect(text).to_have_value(shared)
            expect(trade).to_have_value("child")
            expect(toggle).to_have_attribute("aria-checked", "true")
            expect(field.locator("button", has_text="Off")).to_be_disabled()
            expect(report).to_be_visible()
            expect(report).to_have_accessible_name(heading)
            expect(report.locator("p", has_text="Child trade items is on")).to_have_count(1)
            expect(report).to_contain_text("Zelda and Impa sequence won’t be skipped")
            expect(page.locator("#carry-conflict")).to_be_hidden()
        with page.expect_response("**/api/settings") as changed:
            trade.select_option("off")
        assert changed.value.status == 200, changed.value.text()
        expect(toggle).to_have_attribute("aria-checked", "true")
        expect(field.locator("button", has_text="Off")).to_be_enabled()
        expect(field.locator(".field-notice")).to_have_count(0)
        expect(report).not_to_contain_text("Child trade items is on")
        expect(report).to_be_hidden()
