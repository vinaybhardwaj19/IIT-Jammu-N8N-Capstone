# Re-export agents for salesai-sdr compatibility
import sys, os
SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "Tab2_SalesAI_Agents", "src"))
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from salesai_agents.base import BaseAgent, call_ai
from salesai_agents.email_writer_agent import EmailWriterAgent
from salesai_agents.objection_crm_agents import ObjectionHandlerAgent
from salesai_agents.prospect_research_agent import ProspectResearchAgent
from salesai_agents.lead_qualification_agent import LeadQualificationAgent
from salesai_agents.crm_manager_agent import CRMManagerAgent
from salesai_agents.meeting_coordinator_agent import MeetingCoordinatorAgent
from salesai_agents.deal_health_agent import DealHealthAgent

__all__ = [
    "BaseAgent", "call_ai", "EmailWriterAgent", "ObjectionHandlerAgent",
    "ProspectResearchAgent", "LeadQualificationAgent", "CRMManagerAgent",
    "MeetingCoordinatorAgent", "DealHealthAgent"
]
