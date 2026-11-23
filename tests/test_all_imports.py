import os
import sys
import importlib

root = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
sys.path.insert(0, root)
sys.path.insert(0, os.path.join(root, "Tab2_SalesAI_Agents"))
sys.path.insert(0, os.path.join(root, "Tab2_SalesAI_Agents", "src"))

print("Testing core module imports...")
modules = [
    "app",
    "api_server",
    "gradio_app",
    "workflow_node_engine",
    "salesai_agents.base",
    "salesai_agents.prospect_research_agent",
    "salesai_agents.lead_qualification_agent",
    "salesai_agents.email_writer_agent",
    "salesai_agents.objection_crm_agents",
    "salesai_agents.crm_manager_agent",
    "salesai_agents.meeting_coordinator_agent",
    "salesai_agents.deal_health_agent",
    "salesai_agents.sdk_runtime",
    "tools.crm_database",
    "tools.web_research",
    "tools.email_sender",
    "tools.revops_engine",
    "tools.knowledge_rag",
]

failed = []
for m in modules:
    try:
        mod = importlib.import_module(m)
        print(f"  [OK] {m}")
    except Exception as e:
        print(f"  [FAIL] {m}: {e}")
        failed.append((m, str(e)))

if failed:
    print(f"\nTotal Failures: {len(failed)}")
    sys.exit(1)
else:
    print("\nAll core modules imported cleanly!")
