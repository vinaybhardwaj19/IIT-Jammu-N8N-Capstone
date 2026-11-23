import os
import time
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
SCREENSHOTS_DIR = os.path.join(ROOT, "screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

def capture_more():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        
        # 1. Port 5000 Scrolled views
        try:
            page5000 = browser.new_page(viewport={"width": 1600, "height": 1100}, device_scale_factor=1.5)
            page5000.goto("http://localhost:5000", wait_until="domcontentloaded", timeout=15000)
            time.sleep(2)
            
            # Scroll by 600px to see Analytics & charts
            page5000.evaluate("window.scrollTo(0, 650);")
            time.sleep(1)
            p_an = os.path.join(SCREENSHOTS_DIR, "real_port5000_analytics_view.png")
            page5000.screenshot(path=p_an)
            print(f"Saved {p_an}")
            
            # Scroll down to table
            page5000.evaluate("window.scrollTo(0, 1400);")
            time.sleep(1)
            p_tb = os.path.join(SCREENSHOTS_DIR, "real_port5000_crm_leads_view.png")
            page5000.screenshot(path=p_tb)
            print(f"Saved {p_tb}")
            page5000.close()
        except Exception as e:
            print("Port 5000 error:", e)

        # 2. Port 7860: Click Tab 2 (AI Agents)
        try:
            page7860 = browser.new_page(viewport={"width": 1600, "height": 1100}, device_scale_factor=1.5)
            page7860.goto("http://localhost:7860", wait_until="domcontentloaded", timeout=20000)
            time.sleep(3)
            
            # Click Tab 2 button
            btn2 = page7860.get_by_role("tab", name="Tab 2: AI Agents")
            if btn2.count() > 0:
                btn2.click()
            else:
                page7860.locator("button:has-text('Tab 2')").first.click()
            time.sleep(2)
            
            p_tab2 = os.path.join(SCREENSHOTS_DIR, "real_gradio_tab2_ai_agents_light.png")
            page7860.screenshot(path=p_tab2)
            print(f"Saved {p_tab2}")
            page7860.close()
        except Exception as e:
            print("Port 7860 error:", e)

        browser.close()
    print("Done additional captures!")

if __name__ == "__main__":
    capture_more()
