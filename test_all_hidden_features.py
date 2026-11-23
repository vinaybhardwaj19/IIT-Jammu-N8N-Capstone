import sys
import traceback

sys.stdout.reconfigure(encoding='utf-8')

print("=" * 70)
print("  AUDITING ALL HIDDEN / SIDE FEATURES & CALLBACKS FOR ERRORS")
print("=" * 70)

errors = []

# Test 1: Blueprints & raw JSON export (Line 1801)
print("\n[TEST 1] Testing Workflow Blueprint Selection & Raw JSON Export...")
try:
    import gradio_app
    for wf_id in ["WF-01", "WF-02", "WF-03", "WF-04", "WF-05", "WF-06"]:
        res = gradio_app.get_workflow_detail(wf_id)
        print(f"  • Blueprint {wf_id}: detail={len(res[0])}, graph={len(res[1])}, json={len(res[2])} -> OK")
except Exception as e:
    errors.append(("Blueprint Selection", traceback.format_exc()))
    print(f"  ❌ FAIL: {e}")

# Test 2: Deal Health & Risk Matrix (Line 1967)
print("\n[TEST 2] Testing Deal Health & Slippage Matrix...")
try:
    from tools.revops_engine import generate_risk_matrix_html
    html = generate_risk_matrix_html()
    print(f"  • Risk matrix HTML generated: {len(html)} bytes -> OK")
except Exception as e:
    errors.append(("Risk Matrix", traceback.format_exc()))
    print(f"  ❌ FAIL: {e}")

# Test 3: RevOps ROI Simulator (Line 1976)
print("\n[TEST 3] Testing RevOps ROI & Velocity Simulator...")
try:
    from tools.revops_engine import calculate_deterministic_roi
    res = calculate_deterministic_roi(5, 250, 25000, 4.5)
    print(f"  • ROI Lift: +{res['velocity_lift']}x, HTML: {len(res['html_card'])} bytes -> OK")
except Exception as e:
    errors.append(("RevOps ROI", traceback.format_exc()))
    print(f"  ❌ FAIL: {e}")

# Test 4: Battlecards & Natural Language Knowledge Search RAG (Line 2278-2293)
print("\n[TEST 4] Testing Battlecards & Knowledge RAG Search...")
try:
    from tools.knowledge_rag import search_sales_knowledge, query_battlecard
    card = query_battlecard("hubspot")
    print(f"  • Query battlecard (HubSpot): {card.get('competitor')} -> OK")
    search_res = search_sales_knowledge("How do we position against Salesforce pricing?")
    print(f"  • Knowledge search: {len(search_res)} results found -> OK")
    bc_display = gradio_app.render_battlecard_display("HubSpot Sales Hub")
    print(f"  • Battlecard HTML display: {len(bc_display)} bytes -> OK")
except Exception as e:
    errors.append(("Knowledge RAG", traceback.format_exc()))
    print(f"  ❌ FAIL: {e}")

# Test 5: Add New Lead Form (Line 1940)
print("\n[TEST 5] Testing 'Add New Lead to CRM'...")
try:
    from tools.crm_database import upsert_lead
    new_id = upsert_lead({
        "full_name": "Test Contact",
        "company": "Test Company",
        "email": "test.contact@testcompany.io",
        "budget": "$50,000"
    })
    print(f"  • Added lead to CRM: {new_id} -> OK")
except Exception as e:
    errors.append(("Add Lead", traceback.format_exc()))
    print(f"  ❌ FAIL: {e}")

# Test 6: Sales Coach & Objection Handler (Line 2177)
print("\n[TEST 6] Testing Sales Coach & Objection Handler...")
try:
    from salesai_agents.objection_crm_agents import ObjectionHandlerAgent
    agent = ObjectionHandlerAgent()
    reply = agent.run({
        "objection_text": "Your platform is too expensive compared to HubSpot",
        "lead_company": "Acme Corp",
        "industry": "SaaS"
    })
    print(f"  • Objection handler response: {str(reply)[:60]}... -> OK")
except Exception as e:
    errors.append(("Objection Handler", traceback.format_exc()))
    print(f"  ❌ FAIL: {e}")

# Test 7: Meeting Coordinator (Line 2142)
print("\n[TEST 7] Testing Meeting Coordinator...")
try:
    from salesai_agents.meeting_coordinator_agent import MeetingCoordinatorAgent
    mc = MeetingCoordinatorAgent()
    mc_res = mc.run({
        "action": "schedule",
        "lead": {"full_name": "Priya Sharma", "company": "TechVision", "email": "priya@techvision.io"},
        "meeting_type": "Discovery Call",
        "duration_minutes": 30
    })
    print(f"  • Meeting scheduled: status={mc_res.get('status')} -> OK")
except Exception as e:
    errors.append(("Meeting Coordinator", traceback.format_exc()))
    print(f"  ❌ FAIL: {e}")

# Test 8: End-to-End Full Pipeline (Line 2235)
print("\n[TEST 8] Testing End-to-End Pipeline Handler...")
try:
    # Test function that feeds Line 2272 in gradio_app: run_full_pipeline
    log_out, sum_out = gradio_app.run_full_pipeline(
        "— Enter manually —",
        "Ananya Roy",
        "Nexis Cloud",
        "ananya.roy@nexiscloud.io",
        "VP Engineering",
        "Cloud Data",
        "nexiscloud.io",
        "Looking for automated sales intake"
    )
    print(f"  • Full pipeline output length: log={len(log_out)}, summary={len(sum_out)} -> OK")
except Exception as e:
    errors.append(("Full Pipeline", traceback.format_exc()))
    print(f"  ❌ FAIL: {e}")

# Test 9: Accordion "Full Request & Response Payloads" (Line 1862)
print("\n[TEST 9] Testing Payloads Accordion...")
try:
    trace, payload_json, summary = gradio_app.simulate_n8n_workflow(
        "WF-01: Inbound Lead Capture & Scoring",
        "— Enter manually —",
        "Test Contact",
        "Test Co",
        "test@test.com",
        "CTO",
        "Tech",
        "$50,000",
        "Notes"
    )
    print(f"  • Simulation JSON payload: {len(payload_json)} characters -> OK")
except Exception as e:
    errors.append(("Payloads Accordion", traceback.format_exc()))
    print(f"  ❌ FAIL: {e}")

print("\n" + "=" * 70)
if not errors:
    print("  ALL 9 HIDDEN / SIDE FEATURES AUDITED: 0 ERRORS DETECTED!")
else:
    print(f"  DETECTED {len(errors)} ERRORS:")
    for name, tb in errors:
        print(f"\n--- ERROR IN {name} ---")
        print(tb)
print("=" * 70)
