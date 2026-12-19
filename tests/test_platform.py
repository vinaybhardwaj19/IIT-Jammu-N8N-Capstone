"""
Platform Test Suite for SalesAI SDR & SalesFlow N8N Platform.
Run with: pytest tests/ -v
"""

import os
import sys
import json
import sqlite3
import tempfile
import pytest

# Ensure project directories are in sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

TAB2_PATH = os.path.join(PROJECT_ROOT, "Tab2_SalesAI_Agents")
TAB2_SRC = os.path.join(TAB2_PATH, "src")
if TAB2_PATH not in sys.path:
    sys.path.insert(0, TAB2_PATH)
if TAB2_SRC not in sys.path:
    sys.path.insert(0, TAB2_SRC)


def test_framework_and_library_imports():
    """Verify that core full-stack libraries are correctly importable."""
    import gradio as gr
    import fastapi
    import pydantic
    assert gr.__version__ is not None
    assert fastapi.__version__ is not None
    assert pydantic.__version__ is not None


def test_base_provider_and_environment():
    """Verify provider helper and API keys presence."""
    from salesai_agents.base import AI_PROVIDER, GEMINI_API_KEY, GROQ_API_KEY
    assert AI_PROVIDER in ("gemini", "groq", "openai")
    # Check that client factory function is callable
    from salesai_agents.base import get_ai_client
    assert callable(get_ai_client)


def test_all_six_agents_instantiation():
    """Verify that all six autonomous agents instantiate cleanly."""
    from salesai_agents.prospect_research_agent import ProspectResearchAgent
    from salesai_agents.lead_qualification_agent import LeadQualificationAgent
    from salesai_agents.email_writer_agent import EmailWriterAgent
    from salesai_agents.objection_crm_agents import ObjectionHandlerAgent
    from salesai_agents.crm_manager_agent import CRMManagerAgent
    from salesai_agents.meeting_coordinator_agent import MeetingCoordinatorAgent

    agents = {
        "research": ProspectResearchAgent(),
        "qualify": LeadQualificationAgent(),
        "email": EmailWriterAgent(),
        "objection": ObjectionHandlerAgent(),
        "crm": CRMManagerAgent(),
        "meeting": MeetingCoordinatorAgent(),
    }
    assert len(agents) == 6
    assert agents["research"].name == "ProspectResearchAgent"
    assert agents["qualify"].name == "LeadQualificationAgent"
    assert agents["meeting"].name == "MeetingCoordinatorAgent"


def test_crm_database_initialization_and_deduplication():
    """Verify SQLite CRM initialization and email-based lead deduplication."""
    from tools import crm_database as crm_module

    original_db_path = crm_module.DB_PATH
    test_db_path = os.path.join(tempfile.gettempdir(), f"salesai-test-{os.getpid()}.sqlite3")
    crm_module.DB_PATH = test_db_path

    try:
        crm_module.init_database()
        stats = crm_module.get_pipeline_stats()
        assert isinstance(stats, dict)

        # Insert first lead
        lead_id_1 = crm_module.upsert_lead({
            "lead_id": "TEST-001",
            "full_name": "Alice Tester",
            "email": "alice@example.com",
            "company": "Initial Corp",
        })

        # Update same lead by email
        lead_id_2 = crm_module.upsert_lead({
            "full_name": "Alice Tester Updated",
            "email": "alice@example.com",
            "company": "Updated Corp",
        })

        # Verify deduplication
        assert lead_id_1 == lead_id_2 == "TEST-001"

        with sqlite3.connect(test_db_path) as conn:
            count = conn.execute(
                "SELECT COUNT(*) FROM leads WHERE email = ?",
                ("alice@example.com",)
            ).fetchone()[0]
            row = conn.execute(
                "SELECT lead_id, full_name, company FROM leads WHERE email = ?",
                ("alice@example.com",)
            ).fetchone()

        assert count == 1
        assert row == ("TEST-001", "Alice Tester Updated", "Updated Corp")
    finally:
        crm_module.DB_PATH = original_db_path
        try:
            if os.path.exists(test_db_path):
                os.remove(test_db_path)
        except OSError:
            pass


def test_tab1_n8n_workflow_definitions():
    """Verify that all six N8N workflow JSON files exist, have valid syntax and edges."""
    wf_dir = os.path.join(PROJECT_ROOT, "Tab1_SalesFlow_N8N", "workflows")
    expected_wfs = [
        "01_lead_capture_registration.json",
        "02_ai_lead_scoring_qualification.json",
        "03_sales_rep_assignment_crm.json",
        "04_automated_followup_meeting_scheduler.json",
        "05_proposal_generation_human_approval.json",
        "06_sales_dashboard_analytics_report.json"
    ]
    total_nodes = 0
    workflows = {}

    for wf_file in expected_wfs:
        wf_path = os.path.join(wf_dir, wf_file)
        assert os.path.exists(wf_path), f"Workflow file missing: {wf_file}"
        with open(wf_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert "nodes" in data and len(data["nodes"]) > 0
        assert "connections" in data
        workflows[data["name"]] = data
        total_nodes += len(data["nodes"])

        node_names = {node["name"] for node in data["nodes"]}
        for outputs in data.get("connections", {}).values():
            for branches in outputs.values():
                for branch in branches:
                    assert all(edge.get("node") in node_names for edge in branch)

    assert total_nodes in (50, 56, 58, 70, 72)


def test_tab1_local_json_simulation():
    """Verify deterministic, zero-network local simulation of all 6 workflows."""
    from gradio_app import simulate_n8n_workflow

    synthetic_lead = {
        "lead_preset": "— Enter manually —",
        "custom_name": "Evaluator Test",
        "custom_company": "Acme Global",
        "custom_email": "eval@example.com",
        "custom_role": "VP Engineering",
        "custom_industry": "Software",
        "custom_budget": "$25,000",
        "custom_notes": "Evaluating workflow deterministic execution",
    }

    simulated_nodes = 0
    for wf_id in ("WF-01", "WF-02", "WF-03", "WF-04", "WF-05", "WF-06"):
        log, telemetry, summary = simulate_n8n_workflow(wf_choice=wf_id, **synthetic_lead)
        assert "LOCAL IN-MEMORY ENGINE (ZERO SIDE EFFECTS)" in log
        assert "eval@example.com" in log
        assert "Sandbox Safe (Zero Side Effects)" in summary

        trace_json = telemetry.split("```json\n", 1)[1].split("\n```", 1)[0]
        result = json.loads(trace_json)
        assert result["side_effects"]["n8n_webhook_called"] is False
        simulated_nodes += result["nodes_simulated"]

    assert simulated_nodes in (50, 56, 58, 70, 72)


def test_n8n_runner_posts_to_workflow_webhook(monkeypatch):
    """Live runner must call n8n's webhook instead of mutating the local CRM."""
    from gradio_app import execute_n8n_workflow

    captured = {}

    class FakeResponse:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def read(self, size=-1):
            return b'{"status":"ok"}'

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["payload"] = json.loads(request.data.decode("utf-8"))
        captured["timeout"] = timeout
        return FakeResponse()

    monkeypatch.setattr("tools.web_research.socket.getaddrinfo", lambda *a, **kw: [(2, 1, 6, "", ("93.184.216.34", 0))])
    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    trace, telemetry, summary = execute_n8n_workflow(
        "WF-01",
        "— Enter manually —",
        "Workflow Test",
        "Example Company",
        "workflow-test@example.test",
        "QA Lead",
        "Software",
        "$1,000",
        "Synthetic validation only",
        session_state={"webhook_url": "https://n8n.example.com/webhook/salesflow"},
        progress=None,
    )

    assert captured["url"] == "https://n8n.example.com/webhook/capture-lead"
    assert captured["payload"]["email"] == "workflow-test@example.test"
    assert captured["timeout"] == 30  # updated from 15 → 30 for tight n8n response tolerance
    assert "HTTP status: **200**" in trace
    assert '"status": "ok"' in telemetry
    assert "N8N WEBHOOK RESPONDED" in summary


def test_n8n_runner_does_not_webhook_schedule_workflows(monkeypatch):
    """Scheduled workflows must not be misrepresented as webhook executions."""
    from gradio_app import execute_n8n_workflow

    def unexpected_request(*args, **kwargs):
        raise AssertionError("Schedule workflows must not invoke a webhook")

    monkeypatch.setattr("urllib.request.urlopen", unexpected_request)
    trace, telemetry, summary = execute_n8n_workflow(
        "WF-04", "— Enter manually —", "", "", "", "", "", "", "", progress=None
    )

    assert "schedule-triggered" in trace
    assert telemetry == "{}"
    assert "SCHEDULE TRIGGER" in summary


def test_meeting_coordinator_calendar_invites():
    """Verify 1-click Google Calendar & Outlook invite URLs generated by meeting tooling."""
    from salesai_agents.sdk_runtime import prepare_meeting

    sample_lead = json.dumps({
        "full_name": "Samantha Reed",
        "company": "CloudMatrix Inc",
        "email": "samantha@cloudmatrix.com"
    })
    res_str = prepare_meeting(sample_lead, "discovery")
    res = json.loads(res_str)

    assert res["status"] == "ready"
    assert "calendar.google.com" in res["google_calendar_invite"]
    assert "outlook.live.com" in res["outlook_calendar_invite"]
    assert "CloudMatrix" in res["google_calendar_invite"] or "CloudMatrix" in res["company"]


def test_fastapi_rest_backend():
    """Verify FastAPI backend metadata and routes."""
    from api_server import app
    assert app.title == "SalesAI SDR API"
    routes = [route.path for route in app.routes]
    assert "/health" in routes
    assert "/webhook/n8n" in routes
    assert "/api/deal-health" in routes
    assert "/api/battlecards" in routes
    assert "/api/roi-calculator" in routes


def test_deal_health_sentinel():
    """Verify autonomous RevOps deal health scoring and slippage prediction."""
    from salesai_agents.deal_health_agent import DealHealthAgent
    agent = DealHealthAgent()
    assert agent.name == "DealHealthAgent"
    
    test_lead = {
        "lead_id": "TEST-DEAL-001",
        "company": "Apex Dynamics",
        "pipeline_stage": "Qualified",
        "composite_score": 85,
        "lead_temperature": "Hot",
        "role": "Chief Revenue Officer",
        "phone": "+1-555-0199"
    }
    audit = agent.analyze_deal(test_lead)
    assert audit["health_status"] == "HEALTHY"
    assert audit["health_score"] >= 75
    assert len(audit["next_best_action"]) > 0


def test_competitor_battlecards_rag():
    """Verify competitive battlecard retrieval and ROI benchmark calculations."""
    from tools.knowledge_rag import query_battlecard, get_roi_summary, search_sales_knowledge
    
    hubspot = query_battlecard("HubSpot")
    assert hubspot is not None
    assert "HubSpot" in hubspot["competitor"]
    assert "SalesFlow" in hubspot["salesflow_advantage"]
    
    roi = get_roi_summary(team_size=10, current_crm="Salesforce")
    assert roi["team_size"] == 10
    assert "$75,000" in roi["estimated_annual_savings"]
    
    knowledge = search_sales_knowledge("What about Salesforce?")
    assert "Salesforce" in knowledge


def test_human_in_the_loop_supervisory_system(monkeypatch):
    """Verify Human-in-the-Loop (HITL) queue creation, supervisory approval, rejection, and API."""
    from tools import crm_database as crm_module
    from tools.crm_database import (
        create_approval_request, get_pending_approvals, get_approval_by_token,
        process_approval_decision,
    )
    from fastapi.testclient import TestClient
    from api_server import app

    monkeypatch.setenv("API_AUTH_TOKEN", "test-api-token-hitl")

    original_db_path = crm_module.DB_PATH
    test_db_path = os.path.join(tempfile.gettempdir(), f"salesai-hitl-main-{os.getpid()}.sqlite3")
    crm_module.DB_PATH = test_db_path
    try:
        crm_module.init_database(force=True)

        # 1. Enqueue new proposal approval
        item = create_approval_request(
            item_type="proposal",
            title="Test Enterprise Contract",
            ai_draft="Commercial Draft for Review",
            lead_name="Test Sponsor",
            lead_company="Test Corp",
            lead_email="test@testcorp.com",
            deal_amount="$50,000",
            risk_level="Low"
        )
        token = item["approval_token"]
        assert token.startswith("HITL-AUTH-")

        # 2. Check pending
        pending = get_pending_approvals()
        tokens = [p["approval_token"] for p in pending]
        assert token in tokens

        # 3. Test Human Edit & Approval
        dec_res = process_approval_decision(
            token_or_id=token,
            decision="edit",
            feedback="Adjusted payment schedule",
            reviewed_by="Sales Director",
            edited_text="Final Human-Approved Proposal"
        )
        assert dec_res["success"] is True
        assert dec_res["decision"] == "Approved (Human Edited)"

        # 4. Verify token state updated
        updated = get_approval_by_token(token)
        assert updated["status"] == "Approved (Human Edited)"
        assert updated["human_feedback"] == "Adjusted payment schedule"
        assert updated["ai_draft"] == "Final Human-Approved Proposal"

        # 5. Verify FastAPI HITL endpoints (authenticated)
        client = TestClient(app)
        headers = {"Authorization": "Bearer test-api-token-hitl"}
        resp = client.get("/api/hitl/pending", headers=headers)
        assert resp.status_code == 200
        assert "pending_count" in resp.json()

        hist_resp = client.get("/api/hitl/history", headers=headers)
        assert hist_resp.status_code == 200
        assert "total_decisions" in hist_resp.json()
    finally:
        crm_module.DB_PATH = original_db_path
        if os.path.exists(test_db_path):
            os.remove(test_db_path)


def test_hitl_create_approval_with_unseen_lead_id():
    """Verify create_approval_request inserts parent lead using estimated_deal_size without SQL errors."""
    from tools import crm_database as crm_module

    original_db_path = crm_module.DB_PATH
    test_db_path = os.path.join(tempfile.gettempdir(), f"salesai-hitl-unseen-{os.getpid()}.sqlite3")
    crm_module.DB_PATH = test_db_path
    try:
        crm_module.init_database(force=True)
        item = crm_module.create_approval_request(
            item_type="proposal",
            title="New Lead Proposal",
            ai_draft="Draft body",
            lead_id="UNSEEN-LEAD-999",
            lead_name="Jordan Blake",
            lead_company="Nova Cloud",
            lead_email="jordan@novacloud.io",
            deal_amount="$75,000",
        )
        assert item["approval_token"].startswith("HITL-AUTH-")
        lead_row = crm_module.get_lead("UNSEEN-LEAD-999")
        assert lead_row is not None
        assert lead_row["estimated_deal_size"] == "$75,000"
    finally:
        crm_module.DB_PATH = original_db_path
        if os.path.exists(test_db_path):
            os.remove(test_db_path)


def test_upsert_lead_partial_update_preserves_fields():
    """Verify partial upsert_lead updates do not wipe existing enrichment/scoring fields."""
    from tools import crm_database as crm_module

    original_db_path = crm_module.DB_PATH
    test_db_path = os.path.join(tempfile.gettempdir(), f"salesai-partial-{os.getpid()}.sqlite3")
    crm_module.DB_PATH = test_db_path
    try:
        crm_module.init_database(force=True)
        lead_id = crm_module.upsert_lead({
            "lead_id": "PARTIAL-001",
            "full_name": "Elena Rostova",
            "role": "VP Revenue",
            "email": "elena@acme-rev.io",
            "phone": "+1-555-0100",
            "company": "Acme Rev",
            "website": "https://acme-rev.io",
            "notes": "Enterprise expansion",
            "pipeline_stage": "Qualified",
            "lead_temperature": "Hot",
            "composite_score": 89,
            "deal_probability": 75,
            "estimated_deal_size": "$80,000",
            "assigned_to": "Sarah Jenkins",
        })
        assert lead_id == "PARTIAL-001"

        # Partial update with only lead_id + stage
        crm_module.upsert_lead({
            "lead_id": "PARTIAL-001",
            "stage": "Proposal Sent",
        })
        updated = crm_module.get_lead("PARTIAL-001")
        assert updated["pipeline_stage"] == "Proposal Sent"
        assert updated["phone"] == "+1-555-0100"
        assert updated["website"] == "https://acme-rev.io"
        assert updated["notes"] == "Enterprise expansion"
        assert updated["composite_score"] == 89
        assert updated["assigned_to"] == "Sarah Jenkins"
    finally:
        crm_module.DB_PATH = original_db_path
        if os.path.exists(test_db_path):
            os.remove(test_db_path)


def test_kanban_board_html_escapes_xss(monkeypatch):
    """Verify generate_kanban_board_html escapes HTML/event-handler payloads."""
    from tools import revops_engine

    xss_leads = [{
        "lead_id": "XSS-1",
        "full_name": '<img src=x onerror="alert(1)">',
        "company": '<script>alert(2)</script>EvilCorp',
        "role": 'VP <svg onload=alert(3)>',
        "industry": 'SaaS <b onmouseover=alert(4)>Tech</b>',
        "pipeline_stage": "New Lead",
        "lead_temperature": "Hot",
        "composite_score": 80,
        "estimated_deal_size": "$50,000",
    }]
    monkeypatch.setattr(revops_engine, "get_all_leads", lambda limit=200: xss_leads)
    html_out = revops_engine.generate_kanban_board_html()
    assert "<script>alert(2)</script>" not in html_out
    assert "<img src=x" not in html_out
    assert "<svg onload=" not in html_out
    assert "&lt;script&gt;alert(2)&lt;/script&gt;" in html_out
    assert "&lt;img src=x onerror=&quot;alert(1)&quot;&gt;" in html_out


def test_workflow_node_engine_wf01_to_wf06(monkeypatch):
    """Verify run_node_pipeline across WF-01..WF-06 including unique HITL tokens and live WF-06 rollup."""
    from tools import crm_database as crm_module
    import workflow_node_engine as wne

    original_db_path = crm_module.DB_PATH
    test_db_path = os.path.join(tempfile.gettempdir(), f"salesai-wne-{os.getpid()}.sqlite3")
    crm_module.DB_PATH = test_db_path
    monkeypatch.setattr(wne, "call_ai", lambda *args, **kwargs: "")

    try:
        crm_module.init_database(force=True)
        lead_payload = {
            "lead_id": "WNE-TEST-001",
            "full_name": "Nadia Patel",
            "company": "Vertex Cloud",
            "email": "nadia@vertexcloud.io",
            "role": "VP of Engineering",
            "industry": "Cloud",
            "budget": "$60,000",
        }
        tokens = []
        for wf_id in ("WF-01", "WF-02", "WF-03", "WF-04", "WF-05", "WF-06"):
            res = wne.run_node_pipeline(wf_id, lead_payload, is_live_webhook=False, send_live_smtp=False, client_id=f"test-{wf_id}")
            assert res["total_nodes"] > 0
            telemetry = json.loads(res["telemetry_json"])
            assert telemetry["workflow_id"] == wf_id
            node_trace = telemetry["node_trace"]
            if wf_id == "WF-05":
                hitl_nodes = [n for n in node_trace if n["output"].get("approval_gate") == "ARMED"]
                assert hitl_nodes
                assert hitl_nodes[0]["output"]["queue_status"] == "ENQUEUED_IN_HITL_CENTER"
                tokens.append(hitl_nodes[0]["output"]["security_token"])
            if wf_id == "WF-06":
                ai_nodes = [n for n in node_trace if "pipeline_revenue" in n["output"]]
                assert ai_nodes
                assert ai_nodes[0]["output"]["pipeline_revenue"] != "$845,000"

        # Second WF-05 run for the same lead_id must generate a distinct HITL token
        res_repeat = wne.run_node_pipeline("WF-05", lead_payload, is_live_webhook=False, send_live_smtp=False, client_id="test-WF-05-repeat")
        repeat_trace = json.loads(res_repeat["telemetry_json"])["node_trace"]
        hitl_nodes_2 = [n for n in repeat_trace if n["output"].get("approval_gate") == "ARMED"]
        tokens.append(hitl_nodes_2[0]["output"]["security_token"])
        assert len(set(tokens)) == 2
    finally:
        crm_module.DB_PATH = original_db_path
        if os.path.exists(test_db_path):
            os.remove(test_db_path)


def test_web_research_ssrf_blocking():
    """Verify check_website_live blocks loopback and cloud metadata private IPs."""
    from tools.web_research import check_website_live

    res_local = check_website_live("http://127.0.0.1:8000/health")
    assert res_local["live"] is False
    assert "Blocked" in res_local["error"]

    res_meta = check_website_live("http://169.254.169.254/latest/meta-data/")
    assert res_meta["live"] is False
    assert "Blocked" in res_meta["error"]


def test_api_hitl_webhook_auth_and_pipeline_routes(monkeypatch):
    """Verify /api/pipeline/full, /webhook/n8n, and HITL token/production guards."""
    from fastapi.testclient import TestClient
    import api_server
    from tools import crm_database as crm_module

    original_db_path = crm_module.DB_PATH
    test_db_path = os.path.join(tempfile.gettempdir(), f"salesai-api-{os.getpid()}.sqlite3")
    crm_module.DB_PATH = test_db_path

    try:
        crm_module.init_database(force=True)
        client = TestClient(api_server.app)

        # Auth enforced when API_AUTH_TOKEN and WEBHOOK_HMAC_SECRET are configured
        monkeypatch.setenv("API_AUTH_TOKEN", "secret-hitl-token")
        monkeypatch.setenv("WEBHOOK_HMAC_SECRET", "secret-hook-token")
        monkeypatch.setenv("ENVIRONMENT", "production")

        unauth_hitl = client.post("/api/hitl/approve", json={"token": "NONEXISTENT"})
        assert unauth_hitl.status_code == 401

        seed_prod = client.post(
            "/api/hitl/seed",
            headers={"Authorization": "Bearer secret-hitl-token"},
        )
        assert seed_prod.status_code == 403

        unauth_hook = client.post("/webhook/n8n", json={"action": "WF-06", "data": {}})
        assert unauth_hook.status_code == 401

        auth_hook = client.post(
            "/webhook/n8n",
            headers={"X-Webhook-Secret": "secret-hook-token"},
            json={"action": "WF-06", "data": {}},
        )
        assert auth_hook.status_code == 200
        assert auth_hook.json()["workflow"] == "WF-06"

        # Stub agents for fast deterministic /api/pipeline/full check
        fake_agents = {
            "research": type("R", (), {"run": staticmethod(lambda d: {"intelligence": {"pain_points": {"primary_pain": "slow triage"}}})})(),
            "qualify": type("Q", (), {"run": staticmethod(lambda d: {"qualification": {"composite_score": 88, "lead_temperature": "Hot", "qualification_status": "SALES_QUALIFIED_LEAD", "deal_probability": 80, "estimated_deal_size": "$45,000"}})})(),
            "email": type("E", (), {"run": staticmethod(lambda d: {"email": {"subject_line_a": "Test Subject", "estimated_reply_rate": "34%"}})})(),
            "meeting": type("M", (), {"run": staticmethod(lambda d: {"booking_link": "https://cal.example/1", "suggested_times": [{"formatted": "Thu 2 PM"}]})})(),
            "crm": type("C", (), {"run": staticmethod(lambda d: {"lead_id": d["data"]["lead_id"], "status": "success"})})(),
        }
        monkeypatch.setattr(api_server, "agents", lambda: fake_agents)

        unauth_pipe = client.post("/api/pipeline/full", json={
            "full_name": "Sam Rivera",
            "company": "Orbital AI",
            "email": "sam@orbital.ai",
        })
        assert unauth_pipe.status_code == 401

        pipe_resp = client.post(
            "/api/pipeline/full",
            headers={"Authorization": "Bearer secret-hitl-token"},
            json={
                "full_name": "Sam Rivera",
                "company": "Orbital AI",
                "role": "VP Sales",
                "email": "sam@orbital.ai",
                "budget": "$50,000",
            },
        )
        assert pipe_resp.status_code == 200
        assert pipe_resp.json()["summary"]["bant_score"] == 88
        assert pipe_resp.json()["summary"]["outreach_audit_score"] is not None
        assert pipe_resp.json()["summary"]["hitl_approval_token"].startswith("HITL-AUTH-")
    finally:
        crm_module.DB_PATH = original_db_path
        if os.path.exists(test_db_path):
            os.remove(test_db_path)


def test_agent_memory_isolated_across_leads(monkeypatch):
    """Verify stateless BaseAgent.think() does not leak prior lead context, while session_id scopes memory."""
    from salesai_agents.base import BaseAgent
    from salesai_agents import sdk_runtime

    captured_prompts = []
    monkeypatch.setattr(sdk_runtime, "run_agent", lambda agent, prompt, temperature=0.3: (captured_prompts.append(prompt) or "ok"))

    agent = BaseAgent("TestAgent", "Tester", "System instructions")
    agent.think("Secret info about AlphaCorp")
    agent.think("Analyze BetaCorp")
    assert len(captured_prompts) == 2
    assert "AlphaCorp" not in captured_prompts[1]

    # Scoped session memory preserves context only within the same session_id
    agent.think("Remember GammaCorp budget", session_id="sess-gamma")
    agent.think("Follow up on GammaCorp", session_id="sess-gamma")
    agent.think("Follow up on DeltaCorp", session_id="sess-delta")
    assert "GammaCorp" in captured_prompts[3]
    assert "GammaCorp" not in captured_prompts[4]


def test_personalized_fallback_and_roleplay():
    """Verify deterministic fallback personalizes lead fields and returns valid roleplay JSON."""
    from salesai_agents.base import generate_high_load_fallback

    email_raw = generate_high_load_fallback(
        "Write the email and return JSON:\nPROSPECT:\n- Name: Nina Patel\n- Company: Acme Robotics\n- Role: VP of Sales\n- Industry: Robotics",
        system="EmailWriterAgent",
    )
    email_data = json.loads(email_raw)
    assert email_data["fallback_mode"] is True
    assert "Acme Robotics" in email_data["email_body"]
    assert "Nina" in email_data["email_body"]

    rp_raw = generate_high_load_fallback(
        'You are playing the role of a DIFFICULT B2B prospect. Return JSON: {"prospect_response":"...","coaching_tip":"..."}',
        system="ObjectionHandlerAgent",
    )
    rp_data = json.loads(rp_raw)
    assert rp_data["prospect_response"]
    assert rp_data["coaching_tip"]


def test_log_objection_and_case_insensitive_dedup():
    """Verify log_objection accepts empty lead_id without FK errors and upsert_lead deduplicates emails case-insensitively."""
    from tools import crm_database as crm_module

    original_db_path = crm_module.DB_PATH
    test_db_path = os.path.join(tempfile.gettempdir(), f"salesai-obj-{os.getpid()}.sqlite3")
    crm_module.DB_PATH = test_db_path
    try:
        crm_module.init_database(force=True)
        crm_module.log_objection("", "Too expensive", "price", "Focus on TCO")

        id1 = crm_module.upsert_lead({"full_name": "Alex One", "email": "Alex@Company.IO", "company": "Co"})
        id2 = crm_module.upsert_lead({"full_name": "Alex Two", "email": "alex@company.io", "company": "Co"})
        assert id1 == id2
    finally:
        crm_module.DB_PATH = original_db_path
        if os.path.exists(test_db_path):
            os.remove(test_db_path)


def test_n8n_webhook_qualify_extracts_nested_score(monkeypatch):
    """Verify /webhook/n8n action='qualify' reads nested qualification.composite_score instead of defaulting to 82."""
    from fastapi.testclient import TestClient
    import api_server
    from tools import crm_database as crm_module

    original_db_path = crm_module.DB_PATH
    test_db_path = os.path.join(tempfile.gettempdir(), f"salesai-n8n-qual-{os.getpid()}.sqlite3")
    crm_module.DB_PATH = test_db_path
    try:
        crm_module.init_database(force=True)
        monkeypatch.setenv("ENVIRONMENT", "development")
        monkeypatch.setenv("WEBHOOK_HMAC_SECRET", "test-n8n-qual-secret")

        fake_qual = type("Q", (), {
            "run": staticmethod(lambda d: {"qualification": {"composite_score": 45, "lead_temperature": "Warm"}})
        })()
        monkeypatch.setattr(api_server, "agents", lambda: {"qualify": fake_qual})

        client = TestClient(api_server.app)
        resp = client.post(
            "/webhook/n8n",
            headers={"X-Webhook-Secret": "test-n8n-qual-secret"},
            json={
                "action": "qualify",
                "data": {"full_name": "Low Fit Lead", "email": "low@example.com", "company": "SmallCo"},
            },
        )
        assert resp.status_code == 200
        body = resp.json()["result"]
        assert body["score"] == 45
        assert body["pipeline_stage"] == "New Lead"
    finally:
        crm_module.DB_PATH = original_db_path
        if os.path.exists(test_db_path):
            os.remove(test_db_path)


def test_gradio_live_lead_lookup():
    """Verify gradio_app lead selectors reflect newly inserted leads dynamically."""
    from tools import crm_database as crm_module
    import gradio_app

    original_db_path = crm_module.DB_PATH
    test_db_path = os.path.join(tempfile.gettempdir(), f"salesai-gradio-leads-{os.getpid()}.sqlite3")
    crm_module.DB_PATH = test_db_path
    try:
        crm_module.init_database(force=True)
        lead_id = crm_module.upsert_lead({
            "lead_id": "LIVE-UI-001",
            "full_name": "Maya Lin",
            "company": "LiveSync AI",
            "email": "maya@livesync.ai",
            "source": "API",
        })
        choices = gradio_app.get_crm_lead_choices()
        assert any(cid == lead_id for _, cid in choices)
        label = gradio_app.lead_option_label({"full_name": "Maya Lin", "company": "LiveSync AI", "lead_id": lead_id})
        fetched = gradio_app.get_lead_by_label(label)
        assert fetched.get("email") == "maya@livesync.ai"
    finally:
        crm_module.DB_PATH = original_db_path
        if os.path.exists(test_db_path):
            os.remove(test_db_path)


def test_real_lead_verification_blocks_fake_and_saves_verified(monkeypatch):
    """Verify verify_real_lead + /api/lead/verify-and-process reject fake domains and process verified leads."""
    from fastapi.testclient import TestClient
    import api_server
    from tools import crm_database as crm_module
    from tools import web_research as wr

    original_db_path = crm_module.DB_PATH
    test_db_path = os.path.join(tempfile.gettempdir(), f"salesai-verify-{os.getpid()}.sqlite3")
    crm_module.DB_PATH = test_db_path

    # Mock live network lookups for deterministic unit testing
    monkeypatch.setattr(wr, "_lookup_mx_doh", lambda d: ["mx.supabase.io"] if d == "supabase.com" else [])
    monkeypatch.setattr(wr.socket, "getaddrinfo", lambda host, *a, **kw: [(2, 1, 6, "", ("104.18.1.1", 0))] if host == "supabase.com" else (_ for _ in ()).throw(OSError("NXDOMAIN")))
    monkeypatch.setattr(wr, "check_website_live", lambda u: {"live": "supabase.com" in (u or ""), "url": u, "title": "Supabase", "description": "Postgres developer platform", "tech_signals": ["React"]})
    monkeypatch.setattr(wr, "enrich_lead", lambda **kw: {
        "company": kw.get("company_name"),
        "data_sources": ["website", "wikipedia"] if kw.get("company_name") == "Supabase" else [],
        "tech_stack_detected": ["React"],
        "wikipedia_summary": {"found": kw.get("company_name") == "Supabase", "url": "https://en.wikipedia.org/wiki/Supabase"},
        "company_web_info": {"found": kw.get("company_name") == "Supabase", "raw_text": "Supabase platform"},
        "recent_news": [],
    })

    try:
        crm_module.init_database(force=True)
        monkeypatch.setenv("API_AUTH_TOKEN", "test-verify-token")
        client = TestClient(api_server.app)
        headers = {"Authorization": "Bearer test-verify-token"}

        # 1. Fake / placeholder lead must be rejected and NOT saved to CRM
        fake_resp = client.post("/api/lead/verify-and-process", headers=headers, json={
            "full_name": "Fake User",
            "company": "Nowhere Corp",
            "email": "fake@example.test",
        })
        assert fake_resp.status_code == 200
        fake_body = fake_resp.json()
        assert fake_body["status"] == "rejected_unverified"
        assert fake_body["saved_to_db"] is False
        assert fake_body["verification"]["verified_status"] == "UNVERIFIED_OR_FAKE"

        # 2. Real corporate lead with stubbed agents must verify & save to CRM
        fake_research = type("R", (), {"run": staticmethod(lambda d: {"status": "success", "intelligence": {"company_profile": {"estimated_size": "mid-market"}}})})()
        fake_qual = type("Q", (), {"run": staticmethod(lambda d: {"status": "success", "qualification": {"composite_score": 86, "lead_temperature": "Hot", "qualification_status": "SALES_QUALIFIED_LEAD", "deal_probability": 78, "estimated_deal_size": "Enterprise ($50K+)"}})})()
        fake_crm = type("C", (), {"run": staticmethod(lambda d: {"status": "success", "lead_id": crm_module.upsert_lead(d["data"])})})()
        monkeypatch.setattr(api_server, "agents", lambda: {"research": fake_research, "qualify": fake_qual, "crm": fake_crm})

        real_resp = client.post("/api/lead/verify-and-process", headers=headers, json={
            "full_name": "Paul Copplestone",
            "company": "Supabase",
            "email": "paul@supabase.com",
            "role": "CEO",
            "industry": "Developer Tools",
            "budget": "$50,000/year",
        })
        assert real_resp.status_code == 200
        real_body = real_resp.json()
        assert real_body["status"] == "success"
        assert real_body["saved_to_db"] is True
        assert real_body["verification"]["verified_status"] == "VERIFIED_CORPORATE"
        assert real_body["verification"]["mx_records_found"] is True
        assert real_body["composite_score"] == 86
    finally:
        crm_module.DB_PATH = original_db_path
        if os.path.exists(test_db_path):
            os.remove(test_db_path)


def test_n8n_runner_renders_http_422_rejection(monkeypatch):
    """Verify execute_n8n_workflow renders N8N WORKFLOW REJECTED cleanly on HTTP 422."""
    import io
    import urllib.error
    from gradio_app import execute_n8n_workflow

    def fake_urlopen(request, timeout):
        raise urllib.error.HTTPError(
            url=request.full_url,
            code=422,
            msg="Unprocessable Entity",
            hdrs=None,
            fp=io.BytesIO(b'{"status":"REJECTED_UNVERIFIED","code":422,"error":"Lead rejected: domain/MX verification failed","warnings":["Domain failed DNS lookup"]}'),
        )

    monkeypatch.setattr("tools.web_research.socket.getaddrinfo", lambda *a, **kw: [(2, 1, 6, "", ("93.184.216.34", 0))])
    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    trace, telemetry, summary = execute_n8n_workflow(
        "WF-01",
        "— Enter manually —",
        "Fake Tester",
        "Nowhere Corp",
        "fake@nonexistent-domain.xyz",
        "VP",
        "SaaS",
        "$10,000",
        "Test rejection",
        session_state={"webhook_url": "https://n8n.example.com/webhook/salesflow"},
        progress=None,
    )
    assert "HTTP 422" in trace
    assert "N8N WORKFLOW REJECTED (HTTP 422)" in summary
    assert '"rejected": true' in telemetry


def test_phone_and_abstract_api_verification_and_strict_422(monkeypatch):
    """Verify phone pattern validation, Abstract API rejection, and strict=true HTTP 422 response."""
    from fastapi.testclient import TestClient
    import api_server
    from tools import crm_database as crm_module
    from tools import web_research as wr

    # 1. Phone guard rejects synthetic/test numbers and accepts plausible international formats
    bad_phone = wr.verify_phone_number("0000000000")
    assert bad_phone["valid"] is False
    fictional_phone = wr.verify_phone_number("+1-555-0199")
    assert fictional_phone["valid"] is False
    good_phone = wr.verify_phone_number("+1-415-890-1234")
    assert good_phone["valid"] is True

    # 2. Disposable 200+ blocklist catches burner domains
    assert "mailinator.com" in wr._DISPOSABLE_OR_TEST_DOMAINS
    assert "fakemail.net" in wr._DISPOSABLE_OR_TEST_DOMAINS

    # 3. Abstract API undeliverable flag triggers HTTP 422 with strict=true
    monkeypatch.setattr(wr, "_lookup_mx_doh", lambda d: ["mx.supabase.io"])
    monkeypatch.setattr(wr.socket, "getaddrinfo", lambda host, *a, **kw: [(2, 1, 6, "", ("104.18.1.1", 0))])
    monkeypatch.setattr(wr, "check_website_live", lambda u: {"live": True, "url": u, "title": "Supabase"})
    monkeypatch.setattr(wr, "verify_email_abstract_api", lambda email: {"configured": True, "deliverability": "UNDELIVERABLE", "is_disposable_email": False})
    monkeypatch.setattr(wr, "enrich_lead", lambda **kw: {"company": kw.get("company_name"), "data_sources": [], "recent_news": []})

    original_db_path = crm_module.DB_PATH
    test_db_path = os.path.join(tempfile.gettempdir(), f"salesai-strict422-{os.getpid()}.sqlite3")
    crm_module.DB_PATH = test_db_path
    try:
        crm_module.init_database(force=True)
        monkeypatch.setenv("API_AUTH_TOKEN", "test-strict-422-token")
        client = TestClient(api_server.app)
        resp = client.post(
            "/api/lead/verify-and-process?strict=true",
            headers={"Authorization": "Bearer test-strict-422-token"},
            json={"full_name": "Bad Email", "company": "Supabase", "email": "ghost@supabase.com"},
        )
        assert resp.status_code == 422
        body = resp.json()
        assert body["status"] == "rejected_unverified"
        assert body["saved_to_db"] is False
    finally:
        crm_module.DB_PATH = original_db_path
        if os.path.exists(test_db_path):
            os.remove(test_db_path)


def test_sendgrid_real_email_and_postgres_sql_translation(monkeypatch):
    """Verify SendGrid transport path and SQLite->Postgres SQL translation helper."""
    from tools import email_sender as es
    from tools import crm_database as crm_module

    # 1. Mock SendGrid HTTP 202
    monkeypatch.setenv("SENDGRID_API_KEY", "SG.mock-test-key")
    monkeypatch.setenv("SENDGRID_FROM_EMAIL", "vinay@salesflow.ai")
    monkeypatch.setenv("ADMIN_EMAIL", "admin@salesflow.ai")

    sent_calls = []

    class FakeSgResp:
        status_code = 202
        headers = {"X-Message-Id": "sg-msg-123"}
        text = ""

    def fake_post(url, headers=None, json=None, timeout=12):
        sent_calls.append({"url": url, "json": json})
        return FakeSgResp()

    monkeypatch.setattr(es.requests, "post", fake_post)
    res = es.send_cold_email(
        {"full_name": "Paul", "company": "Supabase", "email": "paul@supabase.com"},
        {"subject_line_a": "Hello Paul", "email_body": "<p>Test outreach</p>"},
    )
    assert res["success"] is True
    assert res["transport"] == "sendgrid"
    assert res["status"] == "LIVE_DELIVERED_SENDGRID"
    assert sent_calls[0]["json"]["personalizations"][0]["to"][0]["email"] == "paul@supabase.com"
    assert es.get_smtp_status()["transport"] == "sendgrid"

    # 2. Postgres SQL translation helper keeps string literals intact and rewrites INSERT OR IGNORE + ?
    pg_sql, wants_id = crm_module._translate_sqlite_to_postgres(
        "INSERT INTO emails (lead_id, email_type) VALUES (?, ?)"
    )
    assert pg_sql == "INSERT INTO emails (lead_id, email_type) VALUES (%s, %s) RETURNING id"
    assert wants_id is True
    pg_ins_ign, _ = crm_module._translate_sqlite_to_postgres(
        "INSERT OR IGNORE INTO leads (lead_id, full_name) VALUES (?, ?)"
    )
    assert "ON CONFLICT (lead_id) DO NOTHING" in pg_ins_ign
    assert "%s, %s" in pg_ins_ign


def test_cloud_workflow_json_definitions():
    """Verify cloud_workflows JSON files exist, parse cleanly, and reference valid edges."""
    cloud_dir = os.path.join(PROJECT_ROOT, "Tab1_SalesFlow_N8N", "cloud_workflows")
    for fname in (
        "01_cloud_lead_capture_verify_email.json",
        "02_cloud_batch_bant_qualification.json",
        "03_cloud_daily_digest_schedule.json",
    ):
        fpath = os.path.join(cloud_dir, fname)
        assert os.path.exists(fpath)
        with open(fpath, "r", encoding="utf-8") as f:
            wf = json.load(f)
        node_names = {n["name"] for n in wf["nodes"]}
        for outs in wf.get("connections", {}).values():
            for branches in outs.values():
                for branch in branches:
                    assert all(edge["node"] in node_names for edge in branch)


def test_phase1_api_fail_closed_and_full_route_coverage(monkeypatch):
    """Verify all /api/* routes require auth, fail closed when unconfigured, and keep /health public."""
    from fastapi.testclient import TestClient
    from fastapi.routing import APIRoute
    import api_server

    # 1. Static check: EVERY /api/* route must carry require_api_auth dependency
    api_routes = [
        r for r in api_server.app.routes
        if isinstance(r, APIRoute) and r.path.startswith("/api/")
    ]
    assert len(api_routes) >= 25
    for route in api_routes:
        dep_calls = [d.dependency for d in route.dependencies]
        assert api_server.require_api_auth in dep_calls, f"Missing require_api_auth on {route.methods} {route.path}"

    client = TestClient(api_server.app)

    # 2. Missing secrets + no ALLOW_INSECURE_DEV => fail CLOSED (503), even in development
    monkeypatch.setenv("ENVIRONMENT", "development")
    monkeypatch.delenv("ALLOW_INSECURE_DEV", raising=False)
    monkeypatch.delenv("API_AUTH_TOKEN", raising=False)
    monkeypatch.delenv("HITL_API_TOKEN", raising=False)
    monkeypatch.delenv("WEBHOOK_HMAC_SECRET", raising=False)
    monkeypatch.delenv("WEBHOOK_SECRET", raising=False)

    assert client.get("/health").status_code == 200
    assert client.get("/api/leads").status_code == 503
    assert client.get("/api/pipeline/stats").status_code == 503
    assert client.post("/api/digest/send-admin").status_code == 503
    assert client.post("/webhook/n8n", json={"action": "WF-06", "data": {}}).status_code == 503

    # 3. ALLOW_INSECURE_DEV=true is ignored in production (stays fail CLOSED)
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("ALLOW_INSECURE_DEV", "true")
    assert client.get("/api/leads").status_code == 503
    assert client.post("/webhook/n8n", json={"action": "WF-06", "data": {}}).status_code == 503

    # 4. Configured token rejects missing/wrong token with 401 and allows valid bearer / X-API-Key
    monkeypatch.setenv("API_AUTH_TOKEN", "strong-prod-token")
    for path in ("/api/leads", "/api/pipeline/stats", "/api/hitl/pending", "/api/battlecards"):
        assert client.get(path).status_code == 401
        assert client.get(path, headers={"Authorization": "Bearer wrong"}).status_code == 401
        assert client.get(path, headers={"Authorization": "Bearer strong-prod-token"}).status_code == 200

    assert client.post("/api/email", json={"full_name": "A", "company": "B"}).status_code == 401
    assert client.post("/api/digest/send-admin").status_code == 401


def test_phase1_signed_unsubscribe_and_cors_no_wildcard(monkeypatch):
    """Verify /unsubscribe requires valid HMAC signature and CORS blocks '*' in production."""
    from fastapi.testclient import TestClient
    import api_server
    from tools.email_sender import sign_unsubscribe_email, _wrap_html_template

    monkeypatch.setenv("UNSUBSCRIBE_SECRET", "unsub-secret-key")
    monkeypatch.setenv("PUBLIC_APP_URL", "https://salesflow.example.com")
    client = TestClient(api_server.app)

    # Unsigned or tampered unsubscribe must return 403
    assert client.get("/unsubscribe?email=victim@example.com").status_code == 403
    assert client.get("/unsubscribe?email=victim@example.com&sig=deadbeef").status_code == 403

    sig = sign_unsubscribe_email("user@company.com")
    ok_resp = client.get(f"/unsubscribe?email=user@company.com&sig={sig}")
    assert ok_resp.status_code == 200
    assert "user@company.com" in ok_resp.text

    wrapped = _wrap_html_template("<p>Hello</p>", "Subject", recipient_email="user@company.com")
    assert f"sig={sig}" in wrapped

    # CORS wildcard must be stripped in production
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("ALLOW_INSECURE_DEV", "true")
    monkeypatch.setenv("ALLOWED_ORIGINS", "*,https://app.example.com")
    origins = api_server._build_allowed_origins()
    assert "*" not in origins
    assert "https://app.example.com" in origins


def test_phase1_gradio_auth_and_hitl_action_guard(monkeypatch):
    """Verify Gradio auth helper and handle_hitl_action / create_test_hitl_item fail closed without valid token."""
    import gradio_app
    from tools import crm_database as crm_module

    # Public when GRADIO_AUTH unset; timing-safe callable when set
    monkeypatch.delenv("GRADIO_AUTH", raising=False)
    monkeypatch.delenv("GRADIO_USERNAME", raising=False)
    monkeypatch.delenv("GRADIO_PASSWORD", raising=False)
    assert gradio_app.resolve_gradio_auth() is None

    monkeypatch.setenv("GRADIO_AUTH", "admin:s3cr3t-pass")
    checker = gradio_app.resolve_gradio_auth()
    assert callable(checker)
    assert checker("admin", "s3cr3t-pass") is True
    assert checker("admin", "wrong") is False
    assert checker("other", "s3cr3t-pass") is False

    # handle_hitl_action must block before touching process_approval_decision
    called = []
    monkeypatch.setattr(gradio_app, "process_approval_decision", lambda **kw: called.append(kw) or {"success": True})

    original_db_path = crm_module.DB_PATH
    test_db_path = os.path.join(tempfile.gettempdir(), f"salesai-hitl-guard-{os.getpid()}.sqlite3")
    crm_module.DB_PATH = test_db_path
    try:
        crm_module.init_database(force=True)
        monkeypatch.setenv("ENVIRONMENT", "production")
        monkeypatch.setenv("API_AUTH_TOKEN", "top-secret-hitl")
        monkeypatch.delenv("HITL_ADMIN_PIN", raising=False)
        monkeypatch.delenv("HITL_API_TOKEN", raising=False)

        blocked = gradio_app.handle_hitl_action("HITL-AUTH-FAKE", "approve", "ok", "", "Reviewer", auth_token="")
        assert "Action Blocked" in blocked[0]
        assert called == []

        wrong = gradio_app.handle_hitl_action("HITL-AUTH-FAKE", "approve", "ok", "", "Reviewer", auth_token="bad-pin")
        assert "Action Blocked" in wrong[0]
        assert called == []

        seed_blocked = gradio_app.create_test_hitl_item(auth_token="top-secret-hitl")
        assert "disabled in production" in seed_blocked[0]

        allowed = gradio_app.handle_hitl_action("HITL-AUTH-FAKE", "approve", "ok", "", "Reviewer", auth_token="top-secret-hitl")
        assert len(called) == 1
        assert "Action Blocked" not in allowed[0]
    finally:
        crm_module.DB_PATH = original_db_path
        if os.path.exists(test_db_path):
            os.remove(test_db_path)


def test_phase2_ssrf_guards_in_gradio_and_web_research(monkeypatch):
    """Verify SSRF blocks localhost, private IPs, IPv6 loopback/mapped, and metadata IPs before urlopen."""
    import gradio_app
    from tools.web_research import _validate_public_http_url

    assert _validate_public_http_url("http://127.0.0.1:5678/webhook") is not None
    assert _validate_public_http_url("http://[::1]:5678/webhook") is not None
    assert _validate_public_http_url("http://[::ffff:127.0.0.1]/") is not None
    assert _validate_public_http_url("http://169.254.169.254/latest/meta-data/") is not None
    assert _validate_public_http_url("http://10.0.0.5:8080/internal") is not None

    def fail_if_called(*args, **kwargs):
        raise AssertionError("urlopen must never be called for non-public SSRF URLs")

    monkeypatch.setattr("urllib.request.urlopen", fail_if_called)

    for bad_url in (
        "http://127.0.0.1:5678/webhook/salesflow",
        "http://localhost:5678/webhook/salesflow",
        "http://[::1]:5678/webhook/salesflow",
        "http://169.254.169.254/latest/meta-data/",
        "http://10.20.30.40/webhook/salesflow",
    ):
        trace, _, summary = gradio_app.execute_n8n_workflow(
            "WF-01", "— Enter manually —", "Alice", "Corp", "a@corp.com",
            "CTO", "SaaS", "$10k", "Test", session_state={"webhook_url": bad_url}
        )
        assert "SSRF BLOCKED" in summary
        assert "Blocked webhook endpoint" in trace

        monkeypatch.setenv("N8N_PUBLIC_URL", bad_url)
        assert gradio_app.get_n8n_live_health() == "STANDBY (Local simulation active)"


def test_phase2_xss_escaped_in_audit_digest_and_loop(monkeypatch):
    """Verify DB, user, and LLM strings with XSS payloads are HTML-escaped in audit trail, digest, and loop cards."""
    from fastapi.testclient import TestClient
    import api_server
    import gradio_app
    from tools import crm_database as crm_module

    xss_name = "<script>alert('xss1')</script>"
    xss_company = '<img src=x onerror="alert(2)">'

    original_db_path = crm_module.DB_PATH
    test_db_path = os.path.join(tempfile.gettempdir(), f"salesai-xss-{os.getpid()}.sqlite3")
    crm_module.DB_PATH = test_db_path
    try:
        crm_module.init_database(force=True)
        lid = crm_module.upsert_lead({"full_name": xss_name, "company": xss_company, "email": "x@example.com"})
        crm_module.log_activity(lid, "bant_scored", f"Payload {xss_company}", "ok", xss_name)

        audit_html = gradio_app.render_database_audit_trail_html()
        assert "<script>" not in audit_html
        assert "<img src=x onerror" not in audit_html
        assert "&lt;script&gt;alert" in audit_html

        loop_header = gradio_app.render_loop_summary_header({
            "lead_name": xss_name,
            "company": xss_company,
            "total_iterations": 3,
            "reply_multiplier": "4x",
            "optimized_reply_rate": "20%",
            "baseline_reply_rate": "5%",
            "final_copy": {"reading_grade": 6},
            "iterations": [{"audit": {"predicted_metrics": {"reading_time_sec": 12, "spam_probability_pct": 0}, "heuristics": {"grade_level": 8}}}],
        })
        assert "<script>" not in loop_header
        assert "<img src=x" not in loop_header

        bant_html = gradio_app.render_bant_consensus_display({
            "lead_name": xss_name,
            "company": xss_company,
            "pass_2_adversarial_risks": [xss_company],
            "pass_1_signals": {"budget": xss_name},
            "pass_3_reconciliation": {"routing_action": xss_company},
        })
        assert "<script>" not in bant_html
        assert "<img src=x" not in bant_html

        sent_digest = {}
        monkeypatch.setenv("ADMIN_EMAIL", "admin@example.com")
        monkeypatch.setenv("API_AUTH_TOKEN", "digest-tok")
        monkeypatch.setattr(api_server, "send_email", lambda **kw: sent_digest.update(kw) or {"success": True})
        client = TestClient(api_server.app)
        resp = client.post("/api/digest/send-admin", headers={"Authorization": "Bearer digest-tok"})
        assert resp.status_code == 200
        assert "<script>" not in sent_digest["html_body"]
        assert "<img src=x" not in sent_digest["html_body"]
        assert "&lt;script&gt;" in sent_digest["html_body"]
    finally:
        crm_module.DB_PATH = original_db_path
        if os.path.exists(test_db_path):
            os.remove(test_db_path)


def test_phase2_email_bleach_sanitization():
    """Verify _sanitize_email_html_body strips executable tags/events/javascript URI via bleach."""
    from tools.email_sender import _sanitize_email_html_body

    dirty = (
        '<p>Hello <strong>Team</strong>,</p>'
        '<script>alert("xss")</script>'
        '<img src="x" onerror="alert(1)">'
        '<svg onload="alert(2)"></svg>'
        '<a href="javascript:alert(3)">Bad</a> '
        '<a href="https://salesflow.ai">Good</a>'
    )
    cleaned = _sanitize_email_html_body(dirty)
    assert "<script" not in cleaned.lower()
    assert "alert(\"xss\")" not in cleaned
    assert "onerror" not in cleaned.lower()
    assert "onload" not in cleaned.lower()
    assert "javascript:" not in cleaned.lower()
    assert "<strong>Team</strong>" in cleaned
    assert 'href="https://salesflow.ai"' in cleaned


def test_phase3_n8n_workflows_hardened():
    """Verify all 21 n8n JSONs parse cleanly, validate edges, and enforce Phase 3 security controls."""
    import glob
    import re

    wf_paths = sorted(
        glob.glob(os.path.join(PROJECT_ROOT, "Tab1_SalesFlow_N8N", "workflows", "*.json"))
        + glob.glob(os.path.join(PROJECT_ROOT, "Tab1_SalesFlow_N8N", "cloud_workflows", "*.json"))
        + glob.glob(os.path.join(PROJECT_ROOT, "industry_level_workflows", "*.json"))
    )
    assert len(wf_paths) == 21

    for path in wf_paths:
        with open(path, "r", encoding="utf-8") as f:
            raw = f.read()
        data = json.loads(raw)
        node_names = {n["name"] for n in data["nodes"]}
        for outputs in data.get("connections", {}).values():
            for branches in outputs.values():
                for branch in branches:
                    for edge in branch:
                        assert edge["node"] in node_names, f"Broken edge {edge} in {path}"

        # No unauthenticated webhooks
        for n in data["nodes"]:
            if n["type"] == "n8n-nodes-base.webhook":
                auth = n.get("parameters", {}).get("authentication")
                assert auth and auth != "none", f"Unauthenticated webhook in {path}: {n['name']}"

        # No forbidden leaked endpoints, secrets, or personal IDs
        for forbidden in (
            "exildraw.com", "tmpfiles.org", "file.io", "YOUR_API_HERE",
            "6163095869", "8796980133", "DR FIRASS", "4ebf6cf8-", "vinaybhardwaj3230",
        ):
            assert forbidden not in raw, f"Forbidden literal '{forbidden}' found in {path}"
        assert not re.search(r"sk_[A-Za-z0-9]{20,}", raw), f"Hardcoded ElevenLabs key in {path}"

    # Specific guarantees on 03, 04, 07, cloud_workflows
    with open(os.path.join(PROJECT_ROOT, "industry_level_workflows", "03_whatsapp_ai_customer_support_bot.json"), "r", encoding="utf-8") as f:
        wa = f.read()
    assert "X-Hub-Signature-256" in wa

    with open(os.path.join(PROJECT_ROOT, "industry_level_workflows", "04_jarvis_mcp_productivity_agent.json"), "r", encoding="utf-8") as f:
        mcp = json.load(f)
    mcp_triggers = [n for n in mcp["nodes"] if n["type"] == "@n8n/n8n-nodes-langchain.mcpTrigger"]
    assert len(mcp_triggers) == 5
    for n in mcp_triggers:
        assert n.get("parameters", {}).get("authentication") == "bearerAuth"

    with open(os.path.join(PROJECT_ROOT, "industry_level_workflows", "07_n8n_technical_support_forum_bot.json"), "r", encoding="utf-8") as f:
        forum_raw = f.read()
        forum = json.loads(forum_raw)
    assert r"^https://(www\.reddit\.com|community\.n8n\.io)/" in forum_raw or r"^https://(www\\.reddit\\.com|community\\.n8n\\.io)/" in forum_raw
    tg_out = forum["connections"]["Telegram Trigger - User Message"]["main"][0]
    assert tg_out[0]["node"] == "Telegram From ID Allowlist"

    for cwf in glob.glob(os.path.join(PROJECT_ROOT, "Tab1_SalesFlow_N8N", "cloud_workflows", "*.json")):
        with open(cwf, "r", encoding="utf-8") as f:
            assert "X-Webhook-Secret" in f.read(), f"Missing X-Webhook-Secret in {cwf}"


def test_phase4_pg_pool_and_semicolon_safe_sql(monkeypatch):
    """Verify ThreadedConnectionPool reuse, idempotent close, and semicolon-safe SQL splitting/translation."""
    import psycopg2.pool as pg_pool
    from tools import crm_database as crm_module

    # 1. Semicolon-safe script splitting (string literals, escaped quotes, line/block comments)
    script = """
    INSERT INTO leads (lead_id, notes) VALUES ('L1', 'hello; world; ''quoted;''');
    -- comment with ; inside
    /* block ; comment */
    INSERT INTO leads (lead_id, notes) VALUES ('L2', 'ok;done');
    """
    stmts = crm_module._split_sql_statements(script)
    assert len(stmts) == 2
    assert "'hello; world; ''quoted;'''" in stmts[0]
    assert "'ok;done'" in stmts[1]

    # 2. Question mark inside quotes stays intact
    pg_sql, _ = crm_module._translate_sqlite_to_postgres("SELECT * FROM leads WHERE notes = 'why?' AND lead_id = ?")
    assert "'why?'" in pg_sql
    assert pg_sql.endswith("lead_id = %s")

    # 3. ThreadedConnectionPool wiring
    class FakeRawConn:
        closed = 0
        status = 0
        def cursor(self):
            return object()
        def commit(self):
            pass
        def rollback(self):
            pass

    pool_calls = {"init": 0, "getconn": 0, "putconn": 0}
    class FakePool:
        closed = False
        def __init__(self, **kw):
            pool_calls["init"] += 1
        def getconn(self):
            pool_calls["getconn"] += 1
            return FakeRawConn()
        def putconn(self, conn, close=False):
            pool_calls["putconn"] += 1

    crm_module._PG_POOLS.clear()
    monkeypatch.setattr(pg_pool, "ThreadedConnectionPool", FakePool)
    c1 = crm_module._PgConnectionAdapter("postgresql://user:pass@db.example:5432/app")
    c2 = crm_module._PgConnectionAdapter("postgresql://user:pass@db.example:5432/app")
    c1.close()
    c1.close()  # idempotent
    c2.close()
    assert pool_calls["init"] == 1
    assert pool_calls["getconn"] == 2
    assert pool_calls["putconn"] == 2
    crm_module._PG_POOLS.clear()


def test_phase4_persistent_rate_limiting_and_api_429(monkeypatch):
    """Verify DB-backed rate limiter persists across calls and enforces HTTP 429 on expensive /api/* routes."""
    from fastapi.testclient import TestClient
    import api_server
    import workflow_node_engine as wne
    from tools import crm_database as crm_module

    original_db_path = crm_module.DB_PATH
    test_db_path = os.path.join(tempfile.gettempdir(), f"salesai-ratelimit-{os.getpid()}.sqlite3")
    crm_module.DB_PATH = test_db_path
    try:
        crm_module.init_database(force=True)
        monkeypatch.setattr(wne, "MAX_DEMO_RUNS_PER_HOUR", 2)
        ok1, _ = wne.check_rate_limit(client_id="demo-client-1")
        ok2, _ = wne.check_rate_limit(client_id="demo-client-1")
        ok3, msg3 = wne.check_rate_limit(client_id="demo-client-1")
        assert ok1 is True and ok2 is True and ok3 is False
        assert "rate limit reached" in msg3.lower()

        # BYOK bypasses shared demo quota cleanly
        byok_ok, _ = wne.check_rate_limit(client_id="demo-client-1", custom_api_key="AIzaSy-test-key-123456")
        assert byok_ok is True

        # FastAPI expensive route rate limit -> HTTP 429 on 3rd request
        monkeypatch.setenv("API_AUTH_TOKEN", "rl-secret")
        monkeypatch.setenv("API_RATE_LIMIT_PER_MIN", "2")
        monkeypatch.setenv("API_RATE_LIMIT_WINDOW_SEC", "60")
        monkeypatch.delenv("ADMIN_EMAIL", raising=False)
        client = TestClient(api_server.app)
        hdrs = {"Authorization": "Bearer rl-secret"}
        assert client.post("/api/digest/send-admin", headers=hdrs).status_code == 200
        assert client.post("/api/digest/send-admin", headers=hdrs).status_code == 200
        r3 = client.post("/api/digest/send-admin", headers=hdrs)
        assert r3.status_code == 429
        assert "Retry-After" in r3.headers
    finally:
        crm_module.DB_PATH = original_db_path
        if os.path.exists(test_db_path):
            os.remove(test_db_path)


def test_phase4_container_hardening():
    """Verify Dockerfile uses non-root USER and docker-compose.yml pins n8n version + secure cookie + TLS editor notes."""
    with open(os.path.join(PROJECT_ROOT, "Dockerfile"), "r", encoding="utf-8") as f:
        df = f.read()
    assert "useradd" in df
    assert "USER appuser" in df

    with open(os.path.join(PROJECT_ROOT, "docker-compose.yml"), "r", encoding="utf-8") as f:
        dc = f.read()
    assert "n8nio/n8n:latest" not in dc
    assert "n8nio/n8n:1." in dc
    assert "N8N_SECURE_COOKIE=${N8N_SECURE_COOKIE:-true}" in dc
    assert "127.0.0.1:5678:5678" in dc
    assert "/webhook/*" in dc


def test_sre_graceful_db_fallback_and_auto_recovery(monkeypatch):
    """Verify Cloud SRE circuit breaker + SQLite WAL fallback + credential scrubbing + forced probe recovery."""
    import psycopg2.pool as pg_pool
    from fastapi.testclient import TestClient
    import api_server
    from tools import crm_database as crm_module

    # Point to default DB_PATH so is_postgres_active() returns True when DATABASE_URL is postgresql://
    monkeypatch.setenv("DATABASE_URL", "postgresql://postgres:supersecretpw@bad-supabase.example:5432/postgres")
    crm_module._PG_POOLS.clear()
    crm_module._mark_pg_healthy()

    connect_attempts = {"count": 0}
    healthy = {"ok": False}

    class FakeHealthyConn:
        closed = 0
        status = 0
        def cursor(self):
            class _C:
                description = [("count",)]
                def execute(self, *a, **kw): return self
                def fetchone(self): return (1,)
                def fetchall(self): return [(1,)]
            return _C()
        def commit(self): pass
        def rollback(self): pass

    class FailingOrRecoveringPool:
        closed = False
        def __init__(self, **kw):
            pass
        def getconn(self):
            connect_attempts["count"] += 1
            if not healthy["ok"]:
                raise RuntimeError("could not connect to postgresql://postgres:supersecretpw@bad-supabase.example:5432/postgres")
            return FakeHealthyConn()
        def putconn(self, conn, close=False): pass
        def closeall(self): pass

    monkeypatch.setattr(pg_pool, "ThreadedConnectionPool", FailingOrRecoveringPool)
    monkeypatch.setenv("PG_RETRY_COOLDOWN_SEC", "60")

    try:
        # 1. Failover to SQLite WAL cleanly; /health stays 200 degraded & never leaks secretpw
        client = TestClient(api_server.app)
        r1 = client.get("/health")
        assert r1.status_code == 200
        b1 = r1.json()
        assert b1["status"] == "degraded"
        assert b1["database_fallback_active"] is True
        assert b1["database_status"] == "reconnecting"
        assert "supersecretpw" not in b1["database_error"]
        assert "postgresql://***@" in b1["database_error"]

        # 2. Circuit breaker skips extra Postgres calls during cooldown
        attempts_after_first = connect_attempts["count"]
        r2 = client.get("/health")
        assert r2.status_code == 200
        assert connect_attempts["count"] == attempts_after_first

        # 3. Once Postgres recovers, probe_primary_postgres(force=True) switches back to Supabase PostgreSQL
        healthy["ok"] = True
        recovered = crm_module.probe_primary_postgres(force=True)
        assert recovered["status"] == "connected"
        assert recovered["backend"] == "Supabase PostgreSQL"

        r3 = client.get("/health")
        assert r3.status_code == 200
        b3 = r3.json()
        assert b3["status"] == "healthy"
        assert b3["database_backend"] == "PostgreSQL"
        assert b3["database_status"] == "connected"
        assert "database" not in b3
        assert "total_leads" not in b3
    finally:
        crm_module._PG_POOLS.clear()
        crm_module._mark_pg_healthy()
        crm_module._db_initialized = False


def test_crm_directory_lookup_xss_escape_and_safe_csv_export():
    """Verify optimized CRM directory filtering, XSS escaping, and CSV formula-injection neutralization."""
    import csv
    import gradio_app
    from tools import crm_database as crm_module

    original_db_path = crm_module.DB_PATH
    test_db_path = os.path.join(tempfile.gettempdir(), f"salesai-crm-dir-{os.getpid()}.sqlite3")
    crm_module.DB_PATH = test_db_path
    try:
        crm_module.init_database(force=True)
        crm_module.upsert_lead({
            "lead_id": "LEAD-DIR-1",
            "full_name": "=HYPERLINK(\"http://evil\")",
            "company": "<script>alert(9)</script>",
            "email": "cto@acme-cloud.io",
            "pipeline_stage": "Qualified",
            "lead_temperature": "Hot",
            "composite_score": 92,
            "estimated_deal_size": "$80,000",
        })
        crm_module.upsert_lead({
            "lead_id": "LEAD-DIR-2",
            "full_name": "Low Score Lead",
            "company": "Small Shop",
            "email": "info@small.example",
            "pipeline_stage": "New Lead",
            "lead_temperature": "Cold",
            "composite_score": 30,
        })

        hits = gradio_app.filter_crm_leads(search_q="acme-cloud", stage_filter="Qualified", temp_filter="Hot", min_bant=80)
        assert len(hits) == 1
        assert hits[0]["lead_id"] == "LEAD-DIR-1"

        table_html = gradio_app.render_crm_directory_html(search_q="acme-cloud")
        assert "<script>" not in table_html
        assert "&lt;script&gt;alert(9)&lt;/script&gt;" in table_html

        csv_path = gradio_app.export_crm_directory_csv(search_q="acme-cloud")
        with open(csv_path, "r", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        assert len(rows) == 1
        assert rows[0]["full_name"].startswith("'=HYPERLINK")
    finally:
        crm_module.DB_PATH = original_db_path
        if os.path.exists(test_db_path):
            os.remove(test_db_path)


def test_sales_reliability_apps_script_dnc_copy_and_stitch_endpoints(monkeypatch):
    """Verify Apps Script strict ok check, DNC opt-out enforcement, role pluralization, and Stitch/audit APIs."""
    from fastapi.testclient import TestClient
    import api_server
    import app as unified_app
    from tools import crm_database as crm_module
    from tools import email_sender as es
    from salesai_agents.base import pluralize_role, possessive_name, generate_high_load_fallback

    # 1. Role pluralization & possessive grammar
    assert pluralize_role("VP of Sales") == "VP of Sales leaders"
    assert pluralize_role("CTO") == "CTOs"
    assert possessive_name("TechVision Solutions") == "TechVision Solutions'"
    fb_json = generate_high_load_fallback(
        "Write the email and return JSON.\nName: Priya\nCompany: TechVision Solutions\nRole: VP of Sales\nIndustry: SaaS"
    )
    assert "Saless" not in fb_json
    assert "Solutions's" not in fb_json

    # 2. Apps Script transport rejects HTTP 200 HTML error/login pages and accepts ok:true JSON
    class _FakeResp:
        def __init__(self, status_code, text, json_val=None):
            self.status_code = status_code
            self.text = text
            self._json = json_val
        def json(self):
            if self._json is None:
                raise ValueError("not json")
            return self._json

    monkeypatch.setattr("tools.email_sender.requests.post", lambda *a, **k: _FakeResp(200, "<html>Login required</html>"))
    bad_gas = es._send_via_apps_script("a@b.com", "Sub", "<p>Hi</p>", "Hi", "Sender", "https://script.google.com/exec")
    assert bad_gas["success"] is False
    assert "unconfirmed" in bad_gas["error"].lower()

    monkeypatch.setattr("tools.email_sender.requests.post", lambda *a, **k: _FakeResp(200, '{"ok":false,"error":"quota"}', {"ok": False, "error": "quota"}))
    err_gas = es._send_via_apps_script("a@b.com", "Sub", "<p>Hi</p>", "Hi", "Sender", "https://script.google.com/exec")
    assert err_gas["success"] is False

    monkeypatch.setattr("tools.email_sender.requests.post", lambda *a, **k: _FakeResp(200, '{"ok":true}', {"ok": True}))
    ok_gas = es._send_via_apps_script("a@b.com", "Sub", "<p>Hi</p>", "Hi", "Sender", "https://script.google.com/exec")
    assert ok_gas["success"] is True

    # 3. Signed /unsubscribe persists DNC & blocks HITL dispatch + stage advancement
    original_db_path = crm_module.DB_PATH
    test_db_path = os.path.join(tempfile.gettempdir(), f"salesai-dnc-stitch-{os.getpid()}.sqlite3")
    crm_module.DB_PATH = test_db_path
    try:
        crm_module.init_database(force=True)
        monkeypatch.setenv("API_AUTH_TOKEN", "test-stitch-api-token")
        monkeypatch.setenv("UNSUBSCRIBE_SECRET", "test-unsub-secret-stitch")
        crm_module.upsert_lead({
            "lead_id": "LEAD-DNC-1",
            "full_name": "Opted Out Lead",
            "company": "OptOut Co",
            "email": "optout@optoutco.example",
            "pipeline_stage": "Qualified",
        })
        item = crm_module.create_approval_request(
            lead_id="LEAD-DNC-1",
            item_type="cold_email",
            title="Outreach Approval — OptOut Co",
            lead_name="Opted Out Lead",
            lead_company="OptOut Co",
            lead_email="optout@optoutco.example",
            deal_amount="$45,000",
            ai_draft="Hi, following up on OptOut Co pipeline acceleration.",
        )
        sig = es.sign_unsubscribe_email("optout@optoutco.example")

        client = TestClient(api_server.app)
        unsub_resp = client.get(f"/unsubscribe?email=optout@optoutco.example&sig={sig}")
        assert unsub_resp.status_code == 200
        assert crm_module.is_email_unsubscribed("optout@optoutco.example") is True

        headers = {"X-API-Key": "test-stitch-api-token"}
        leads_resp = client.get("/api/leads", headers=headers).json()
        assert leads_resp["leads"][0]["unsubscribed"] is True

        pending_resp = client.get("/api/hitl/pending", headers=headers).json()
        assert pending_resp["approvals"][0]["unsubscribed"] is True

        # Approving HITL for an unsubscribed recipient must block dispatch & NOT advance stage
        dec = crm_module.process_approval_decision(item["approval_token"], decision="approve")
        assert dec["success"] is True
        assert dec["dispatched"] is False
        assert dec["dispatch_details"]["status"] == "BLOCKED_UNSUBSCRIBED"
        assert crm_module.get_lead("LEAD-DNC-1")["pipeline_stage"] == "Qualified"

        # 4. New API endpoints + /stitch portal + fail-closed checks
        assert client.get("/api/audit").status_code == 401
        assert client.get("/api/metrics").status_code == 401
        audit = client.get("/api/audit", headers=headers)
        assert audit.status_code == 200
        assert audit.json()["unsubscribed_count"] == 1

        metrics = client.get("/api/metrics", headers=headers)
        assert metrics.status_code == 200
        m_json = metrics.json()
        assert m_json["compliance"]["unsubscribed_count"] == 1
        assert "pipeline_value_usd" in m_json
        assert "deal_health_buckets" in m_json

        assert client.get("/api/knowledge/search?q=HubSpot").status_code == 401
        kb = client.get("/api/knowledge/search?q=HubSpot", headers=headers)
        assert kb.status_code == 200

        wfs = client.get("/api/workflows", headers=headers)
        assert wfs.status_code == 200
        w_json = wfs.json()
        assert w_json["count"] == 6
        assert w_json["total_nodes"] > 0
        assert len(w_json["workflows"][0]["nodes"]) > 0

        wf_run = client.post("/api/workflows/run", headers=headers, json={
            "workflow_id": "WF-01",
            "data": {"full_name": "Stitch Tester", "company": "Test Co", "email": "stitch@test.example"}
        })
        assert wf_run.status_code == 200
        assert wf_run.json()["status"] == "processed"

        unified_client = TestClient(unified_app.app)
        root_page = unified_client.get("/")
        assert root_page.status_code == 200
        assert "SalesFlow AI — Graphite" in root_page.text
        stitch_page = unified_client.get("/stitch")
        assert stitch_page.status_code == 200
        assert "Ingestion &amp; 4-Layer Verification Gateway" in stitch_page.text
    finally:
        crm_module.DB_PATH = original_db_path
        if os.path.exists(test_db_path):
            os.remove(test_db_path)






