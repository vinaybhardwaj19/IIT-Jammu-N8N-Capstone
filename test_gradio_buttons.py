import time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1600, "height": 1100})
    page.goto("http://127.0.0.1:7860", wait_until="domcontentloaded")
    page.wait_for_selector(".tab-nav, button", timeout=10000)
    time.sleep(2)
    buttons = [b.inner_text().strip() for b in page.locator("button").all() if b.inner_text().strip()]
    print("Found buttons after mount:", buttons[:20])
    browser.close()
