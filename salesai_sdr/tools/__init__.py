# Re-export tools for salesai-sdr compatibility
import sys, os
SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "Tab2_SalesAI_Agents", "src"))
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from tools import crm_database
from tools import web_research
from tools import email_sender
from tools import knowledge_rag
from tools import revops_engine

__all__ = ["crm_database", "web_research", "email_sender", "knowledge_rag", "revops_engine"]
