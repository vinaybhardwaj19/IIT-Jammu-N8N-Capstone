import time
from playwright.sync_api import sync_playwright

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1600, "height": 950}, device_scale_factor=2)
        try:
            page.goto("http://127.0.0.1:7860", wait_until="domcontentloaded", timeout=15000)
            time.sleep(3)
            page.screenshot(path=r"c:\Users\HP\Downloads\IIT PROJECT 1\screenshots\01_gradio_live_light.png")
            print("Captured 01_gradio_live_light.png")
            
            # Click Tab 2
            tab2 = page.locator("button:has-text('Tab 2: AI Agents')").first
            if tab2.count() > 0:
                tab2.click(force=True)
                time.sleep(2)
                page.screenshot(path=r"c:\Users\HP\Downloads\IIT PROJECT 1\screenshots\08_gradio_tab2_dashboard_light.png")
                print("Captured 08_gradio_tab2_dashboard_light.png")
        except Exception as e:
            print("Error capturing Gradio:", e)
        finally:
            browser.close()

if __name__ == "__main__":
    main()
