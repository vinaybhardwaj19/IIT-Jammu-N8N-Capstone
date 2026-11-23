import os
import sys
import time

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
SCREENSHOTS_DIR = os.path.join(ROOT, "screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1600, "height": 1100}, device_scale_factor=1.5)
    page.goto("http://127.0.0.1:7860", wait_until="domcontentloaded")
    page.wait_for_selector(".tab-nav, button", timeout=15000)
    time.sleep(3)
    
    # Click tab with text containing "AI Agents"
    tab2 = page.locator("button").filter(has_text="AI Agents").first
    print("Found Tab 2 button:", tab2.count())
    if tab2.count() > 0:
        tab2.click(force=True)
        time.sleep(2)
        out_path = os.path.join(SCREENSHOTS_DIR, "real_gradio_tab2_ai_agents_light.png")
        page.screenshot(path=out_path)
        print(f"Captured real Tab 2: {out_path}")
        
        # Sub-tab: Email Writer
        try:
            email_tab = page.locator("button").filter(has_text="Email Writer").first
            if email_tab.count() > 0:
                email_tab.click(force=True)
                time.sleep(2)
                out_email = os.path.join(SCREENSHOTS_DIR, "real_gradio_tab2_email_writer.png")
                page.screenshot(path=out_email)
                print(f"Captured real Email Writer: {out_email}")
        except Exception as e:
            print("Email subtab error:", e)

        # Sub-tab: Qualification Agent
        try:
            qual_tab = page.locator("button").filter(has_text="Qualification").first
            if qual_tab.count() > 0:
                qual_tab.click(force=True)
                time.sleep(2)
                out_qual = os.path.join(SCREENSHOTS_DIR, "real_gradio_tab2_qualification.png")
                page.screenshot(path=out_qual)
                print(f"Captured real Qualification Agent: {out_qual}")
        except Exception as e:
            print("Qualification subtab error:", e)

    # Click tab with text containing "CRM Lead Tracker" or "Kanban"
    crm_tab = page.locator("button").filter(has_text="CRM").first
    if crm_tab.count() > 0:
        crm_tab.click(force=True)
        time.sleep(2)
        out_crm = os.path.join(SCREENSHOTS_DIR, "real_gradio_crm_lead_tracker.png")
        page.screenshot(path=out_crm)
        print(f"Captured real CRM Tracker: {out_crm}")

    browser.close()
    print("Completed real Gradio captures!")
