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

    assert total_nodes in (50, 56, 58, 70)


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

    assert simulated_nodes in (50, 56, 58, 70)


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
        session_state={"webhook_url": "http://127.0.0.1:5678/webhook/salesflow"},
        progress=None,
    )

    assert captured["url"] == "http://127.0.0.1:5678/webhook/capture-lead"
    assert captured["payload"]["email"] == "workflow-test@example.test"
    assert captured["timeout"] == 15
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


def test_human_in_the_loop_supervisory_system():
    """Verify Human-in-the-Loop (HITL) queue creation, supervisory approval, rejection, and API."""
    from tools.crm_database import (
        create_approval_request, get_pending_approvals, get_approval_by_token,
        process_approval_decision, get_approval_history
    )
    from fastapi.testclient import TestClient
    from api_server import app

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
    
    # 5. Verify FastAPI HITL endpoints
    client = TestClient(app)
    resp = client.get("/api/hitl/pending")
    assert resp.status_code == 200
    assert "pending_count" in resp.json()
    
    hist_resp = client.get("/api/hitl/history")
    assert hist_resp.status_code == 200
    assert "total_decisions" in hist_resp.json()


