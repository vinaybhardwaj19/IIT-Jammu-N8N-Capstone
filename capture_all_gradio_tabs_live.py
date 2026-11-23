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
    page = browser.new_page(viewport={"width": 1600, "height": 1150}, device_scale_factor=1.5)
    page.goto("http://127.0.0.1:7860", wait_until="domcontentloaded")
    page.wait_for_selector(".tab-nav, button", timeout=20000)
    time.sleep(3)
    
    # 1. Blueprint Gallery
    p1 = os.path.join(SCREENSHOTS_DIR, "real_01_workflow_blueprint_gallery.png")
    page.screenshot(path=p1)
    print(f"Saved: {p1}")

    # 2. Live Workflow Runner
    btn_runner = page.locator("button").filter(has_text="Live Workflow Runner").first
    if btn_runner.count() > 0:
        btn_runner.click(force=True)
        time.sleep(2)
        p2 = os.path.join(SCREENSHOTS_DIR, "real_02_live_workflow_runner.png")
        page.screenshot(path=p2)
        print(f"Saved: {p2}")

    # 3. CRM Lead Tracker & Kanban
    btn_crm = page.locator("button").filter(has_text="CRM Lead Tracker").first
    if btn_crm.count() > 0:
        btn_crm.click(force=True)
        time.sleep(2)
        p3 = os.path.join(SCREENSHOTS_DIR, "real_03_crm_kanban_board.png")
        page.screenshot(path=p3)
        print(f"Saved: {p3}")

        # Sub-tab: Pipeline Analytics
        btn_kpi = page.locator("button").filter(has_text="Pipeline Analytics").first
        if btn_kpi.count() > 0:
            btn_kpi.click(force=True)
            time.sleep(2)
            p4 = os.path.join(SCREENSHOTS_DIR, "real_04_pipeline_analytics_records.png")
            page.screenshot(path=p4)
            print(f"Saved: {p4}")

        # Sub-tab: Deal Health & Slippage
        btn_health = page.locator("button").filter(has_text="Deal Health").first
        if btn_health.count() > 0:
            btn_health.click(force=True)
            time.sleep(2)
            p5 = os.path.join(SCREENSHOTS_DIR, "real_05_deal_health_slippage.png")
            page.screenshot(path=p5)
            print(f"Saved: {p5}")

    # 4. AI Sales Copilot & Tools (Project 2 Agents)
    btn_ai = page.locator("button").filter(has_text="AI Sales Copilot").first
    if btn_ai.count() > 0:
        btn_ai.click(force=True)
        time.sleep(2)
        p6 = os.path.join(SCREENSHOTS_DIR, "real_06_ai_sales_copilot_research.png")
        page.screenshot(path=p6)
        print(f"Saved: {p6}")

        # Sub-tab: BANT Qualification
        btn_bant = page.locator("button").filter(has_text="BANT Qualification").first
        if btn_bant.count() > 0:
            btn_bant.click(force=True)
            time.sleep(2)
            p7 = os.path.join(SCREENSHOTS_DIR, "real_07_bant_qualification_agent.png")
            page.screenshot(path=p7)
            print(f"Saved: {p7}")

        # Sub-tab: 5-Touch Cadence Writer
        btn_email = page.locator("button").filter(has_text="5-Touch Cadence").first
        if btn_email.count() > 0:
            btn_email.click(force=True)
            time.sleep(2)
            p8 = os.path.join(SCREENSHOTS_DIR, "real_08_cadence_email_writer.png")
            page.screenshot(path=p8)
            print(f"Saved: {p8}")

        # Sub-tab: Sales Coach & Objections
        btn_coach = page.locator("button").filter(has_text="Sales Coach").first
        if btn_coach.count() > 0:
            btn_coach.click(force=True)
            time.sleep(2)
            p9 = os.path.join(SCREENSHOTS_DIR, "real_09_sales_coach_objections.png")
            page.screenshot(path=p9)
            print(f"Saved: {p9}")

        # Sub-tab: Competitor Battlecards
        btn_rag = page.locator("button").filter(has_text="Competitor Battlecards").first
        if btn_rag.count() > 0:
            btn_rag.click(force=True)
            time.sleep(2)
            p10 = os.path.join(SCREENSHOTS_DIR, "real_10_competitor_battlecards_rag.png")
            page.screenshot(path=p10)
            print(f"Saved: {p10}")

    browser.close()
    print("ALL REAL SCREENSHOTS CAPTURED SUCCESSFULLY!")
