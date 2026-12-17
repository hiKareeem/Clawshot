"""The real Settings surface toggles the provisional option; no native actions."""

from test_ui import running_server
from test_ui_browser import browser_page as browser_page
from test_ui_browser import playwright, shot


def test_first_pull_option_is_off_then_replays_its_selected_value(browser_page):
    page = browser_page
    with running_server() as server:
        page.goto(f"http://127.0.0.1:{server.server_port}{server.prefix}")
        page.locator("#release-consent-no").click()
        page.locator('button[data-screen="settings"]').click()
        control = page.get_by_role("switch", name="Short first Master Sword pull (experimental)", exact=True)
        playwright.expect(control).to_be_visible()
        playwright.expect(control).to_have_attribute("aria-checked", "false")
        control.get_by_role("button", name="On", exact=True).click()
        playwright.expect(control).to_have_attribute("aria-checked", "true")
        page.wait_for_function("document.querySelector('#settings-string').value !== 'CS1'")
        shot(page, "first-pull-option-on.png")
        control.get_by_role("button", name="Off", exact=True).click()
        playwright.expect(control).to_have_attribute("aria-checked", "false")
