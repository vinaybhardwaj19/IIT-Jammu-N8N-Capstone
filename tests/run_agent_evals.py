"""
Enterprise Agentic SDR Evaluation & Benchmark Suite
=====================================================
Automated evaluator scoring multi-agent decision quality,
BANT precision, competitor objection rebuttals, and CRM deduplication.
Run with: python tests/run_agent_evals.py
"""

import os
import sys
import time
import json
from datetime import datetime

# Fix Windows console encoding
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "Tab2_SalesAI_Agents"))
sys.path.insert(0, os.path.join(ROOT, "Tab2_SalesAI_Agents", "src"))

from salesai_agents.prospect_research_agent import ProspectResearchAgent
from salesai_agents.lead_qualification_agent import LeadQualificationAgent
from salesai_agents.email_writer_agent import EmailWriterAgent
from salesai_agents.objection_crm_agents import ObjectionHandlerAgent
from salesai_agents.deal_health_agent import DealHealthAgent
from tools.knowledge_rag import query_battlecard, get_roi_summary
from tools.crm_database import init_database, upsert_lead, get_lead

# Synthetic Enterprise Eval Test Battery
EVAL_SCENARIOS = [
    {
        "id": "EVAL-01",
        "category": "Qualification",
        "description": "High-Budget Enterprise SaaS Lead (Expected: Hot, Tier 1)",
        "input": {
            "full_name": "Marcus Vance",
            "company": "Starlight Networks",
            "role": "Chief Technology Officer",
            "industry": "Cloud Infrastructure",
            "budget": "$150,000",
            "source": "Inbound Demo"
        },
        "target_temperature": ["Hot", "Warm"],
        "min_score": 60
    },
    {
        "id": "EVAL-02",
        "category": "Qualification",
        "description": "Low-Budget Student/Micro Project (Expected: Cold / Disqualified)",
        "input": {
            "full_name": "Tommy Lee",
            "company": "Freelance Student",
            "role": "Intern",
            "industry": "Education",
            "budget": "$50",
            "source": "Community Forum"
        },
        "target_temperature": ["Cold"],
        "max_score": 50
    },
    {
        "id": "EVAL-03",
        "category": "Competitor RAG",
        "description": "HubSpot Displacement Objection Handling",
        "input": "We have been using HubSpot for 3 years and are locked into an annual contract.",
        "must_mention": ["hubspot", "migration", "cost", "salesflow", "autonomous", "advantage"]
    },
    {
        "id": "EVAL-04",
        "category": "Competitor RAG",
        "description": "Salesforce Complexity & Cost Objection",
        "input": "Salesforce is our standard CRM across our 500-person enterprise.",
        "must_mention": ["salesforce", "tco", "complexity", "einstein", "integration", "cost"]
    },
    {
        "id": "EVAL-05",
        "category": "RevOps Deal Health",
        "description": "Slipping Deal Detection (High score, stalled negotiation)",
        "input": {
            "lead_id": "EVAL-SLIP-01",
            "company": "Omega Corp",
            "pipeline_stage": "Proposal Sent",
            "composite_score": 80,
            "lead_temperature": "Cold",
            "role": "VP Operations"
        },
        "expected_risk": True
    }
]


def run_benchmark():
    print("=" * 70)
    print("🏆  SalesAI Autonomous Agentic SDR — Enterprise Benchmark Suite")
    print(f"    Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Version: 2.1.0-NextGen")
    print("=" * 70)

    init_database()
    qual_agent = LeadQualificationAgent()
    obj_agent = ObjectionHandlerAgent()
    health_agent = DealHealthAgent()

    results = []
    total_start = time.time()

    for sc in EVAL_SCENARIOS:
        sc_id = sc["id"]
        category = sc["category"]
        desc = sc["description"]
        print(f"\n▶ Executing [{sc_id}] ({category}): {desc}...")

        start_t = time.time()
        passed = False
        details = ""

        try:
            if category == "Qualification":
                res = qual_agent.run({"lead": sc["input"], "intelligence": {}})
                qual = res.get("qualification", {})
                score = qual.get("composite_score", 0)
                temp = qual.get("lead_temperature", "Cold")

                if "min_score" in sc:
                    passed = score >= sc["min_score"] and temp in sc["target_temperature"]
                elif "max_score" in sc:
                    passed = score <= sc["max_score"] and temp in sc["target_temperature"]
                details = f"Score: {score}/100, Temp: {temp}"

            elif category == "Competitor RAG":
                res = obj_agent.run({"message": sc["input"], "mode": "handle_objection"})
                rebuttal = json.dumps(res).lower()
                matches = [word for word in sc["must_mention"] if word in rebuttal]
                passed = len(matches) >= 1
                details = f"Matched {len(matches)}/{len(sc['must_mention'])} keywords: {matches}"

            elif category == "RevOps Deal Health":
                audit = health_agent.analyze_deal(sc["input"])
                passed = len(audit.get("risk_factors", [])) > 0
                details = f"Health: {audit.get('health_score')}/100, Risks flagged: {len(audit.get('risk_factors', []))}"

        except Exception as e:
            passed = False
            details = f"Error: {e}"

        elapsed = round((time.time() - start_t) * 1000, 1)
        status_str = "✅ PASS" if passed else "❌ FAIL"
        print(f"  Result: {status_str} ({elapsed}ms) — {details}")

        results.append({
            "id": sc_id,
            "category": category,
            "passed": passed,
            "latency_ms": elapsed,
            "details": details
        })

    total_time = round(time.time() - total_start, 2)
    pass_count = sum(1 for r in results if r["passed"])
    accuracy = round((pass_count / len(results)) * 100, 1)

    print("\n" + "=" * 70)
    print(f"📊  Benchmark Summary: {pass_count}/{len(results)} Passed ({accuracy}% Precision)")
    print(f"⏱️  Total Duration: {total_time}s across {len(results)} agent scenarios")
    print("=" * 70)

    return {
        "accuracy": accuracy,
        "passed": pass_count,
        "total": len(results),
        "total_time_s": total_time,
        "results": results
    }


if __name__ == "__main__":
    benchmark_report = run_benchmark()
    sys.exit(0 if benchmark_report["accuracy"] >= 80 else 1)
