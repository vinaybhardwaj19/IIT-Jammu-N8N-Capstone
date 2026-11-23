import os
import sys
import time
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
SCREENSHOTS_DIR = os.path.join(ROOT, "screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

def capture_all():
    print("Capturing REAL, live screenshots from running services...", flush=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        
        # ─────────────────────────────────────────────────────────────
        # 1. PORT 5000: Evaluation Portal (SalesFlow AI / n8n Capstone Platform)
        # ─────────────────────────────────────────────────────────────
        try:
            print("1. Accessing http://localhost:5000 ...", flush=True)
            page5000 = browser.new_page(viewport={"width": 1600, "height": 1100}, device_scale_factor=1.5)
            page5000.goto("http://localhost:5000", wait_until="domcontentloaded", timeout=15000)
            time.sleep(2)
            
            # Full top view / lead intake
            p1 = os.path.join(SCREENSHOTS_DIR, "real_port5000_portal_overview.png")
            page5000.screenshot(path=p1)
            print(f"   -> Saved {p1}")
            
            # Scroll to Analytics / KPI section if present
            analytics_el = page5000.locator("#analytics, .analytics-section, text=Analytics, text=Pipeline").first
            if analytics_el.count() > 0:
                analytics_el.scroll_into_view_if_needed()
                time.sleep(1)
                p2 = os.path.join(SCREENSHOTS_DIR, "real_port5000_analytics_dashboard.png")
                page5000.screenshot(path=p2)
                print(f"   -> Saved {p2}")

            # Scroll to Leads table section
            leads_el = page5000.locator("#leads, .leads-table, table, text=Leads").first
            if leads_el.count() > 0:
                leads_el.scroll_into_view_if_needed()
                time.sleep(1)
                p3 = os.path.join(SCREENSHOTS_DIR, "real_port5000_crm_leads_table.png")
                page5000.screenshot(path=p3)
                print(f"   -> Saved {p3}")
                
            page5000.close()
        except Exception as e:
            print("Error capturing port 5000:", e)

        # ─────────────────────────────────────────────────────────────
        # 2. PORT 8000: FastAPI Backend Swagger Docs
        # ─────────────────────────────────────────────────────────────
        try:
            print("2. Accessing http://localhost:8000/docs ...", flush=True)
            page8000 = browser.new_page(viewport={"width": 1600, "height": 1000}, device_scale_factor=1.5)
            page8000.goto("http://localhost:8000/docs", wait_until="domcontentloaded", timeout=15000)
            time.sleep(2)
            p4 = os.path.join(SCREENSHOTS_DIR, "real_port8000_fastapi_swagger_docs.png")
            page8000.screenshot(path=p4)
            print(f"   -> Saved {p4}")
            page8000.close()
        except Exception as e:
            print("Error capturing port 8000:", e)

        # ─────────────────────────────────────────────────────────────
        # 3. PORT 7860: Gradio Dashboard (Tab 1, Tab 2, Tab 3)
        # ─────────────────────────────────────────────────────────────
        try:
            print("3. Accessing http://localhost:7860 (Gradio Dashboard) ...", flush=True)
            page7860 = browser.new_page(viewport={"width": 1600, "height": 1100}, device_scale_factor=1.5)
            page7860.goto("http://localhost:7860", wait_until="domcontentloaded", timeout=20000)
            time.sleep(3)
            
            # Tab 1 Canvas/Gallery view
            p5 = os.path.join(SCREENSHOTS_DIR, "real_gradio_tab1_gallery.png")
            page7860.screenshot(path=p5)
            print(f"   -> Saved {p5}")
            
            # Tab 2: AI Agents
            tab2 = page7860.locator("button:has-text('Tab 2: AI Agents')").first
            if tab2.count() > 0:
                tab2.click(force=True)
                time.sleep(2)
                p6 = os.path.join(SCREENSHOTS_DIR, "real_gradio_tab2_ai_agents.png")
                page7860.screenshot(path=p6)
                print(f"   -> Saved {p6}")

            # Tab 3 / Lead Tracker / Kanban
            kanban_btn = page7860.locator("button:has-text('CRM Lead Tracker'), button:has-text('Kanban'), button:has-text('Pipeline')").first
            if kanban_btn.count() > 0:
                kanban_btn.click(force=True)
                time.sleep(2)
                p7 = os.path.join(SCREENSHOTS_DIR, "real_gradio_crm_kanban_tracker.png")
                page7860.screenshot(path=p7)
                print(f"   -> Saved {p7}")

            page7860.close()
        except Exception as e:
            print("Error capturing port 7860:", e)

        browser.close()
    print("REAL SCREENSHOT CAPTURE COMPLETE!", flush=True)

if __name__ == "__main__":
    capture_all()
