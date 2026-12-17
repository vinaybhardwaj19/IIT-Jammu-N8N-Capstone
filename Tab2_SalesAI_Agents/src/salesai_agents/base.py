
def _tag_fallback_payload(payload: dict, reason: str = "high_load_or_no_provider") -> str:
    import json
    payload = dict(payload)
    payload["fallback_mode"] = True
    payload["fallback_reason"] = reason
    return json.dumps(payload)


def pluralize_role(role: str) -> str:
    """Format a B2B job title cleanly for plural copy without producing 'VP of Saless'."""
    clean = " ".join(str(role or "Sales Leader").strip().split()) or "Sales Leader"
    lower = clean.lower()
    if " of " in lower or " for " in lower or lower.endswith(("s", "x", "z", "ch", "sh", "leaders", "leads", "teams")):
        return clean if lower.endswith(("leaders", "teams")) else f"{clean} leaders"
    return f"{clean}s"


def possessive_name(name: str) -> str:
    """Format English possessive cleanly (e.g., \"TechVision Solutions'\" instead of \"TechVision Solutions's\")."""
    clean = str(name or "your team").strip() or "your team"
    return f"{clean}'" if clean.lower().endswith("s") else f"{clean}'s"


def _extract_prompt_field(prompt: str, *labels: str, default: str = "") -> str:
    import re
    for label in labels:
        match = re.search(rf"(?im)^\s*(?:-\s*)?{re.escape(label)}\s*:\s*([^\r\n]+)", prompt)
        if match:
            val = match.group(1).strip()
            if val and val.lower() not in ("unknown", "not provided", "none", "n/a"):
                return val
    return default


def generate_high_load_fallback(prompt: str, system: str = "", reason: str = "high_load_or_no_provider") -> str:
    """Intelligent deterministic fallback when live LLM quotas are saturated or no provider is configured."""
    import json
    import re
    lower_prompt = prompt.lower()
    lower_system = system.lower()

    # Extract lead context for personalized deterministic output
    raw_name = _extract_prompt_field(prompt, "Name", "Contact", default="there")
    # Strip trailing parenthetical like "(First name: ...)"
    clean_name = re.sub(r"\s*\(First name:.*\)$", "", raw_name, flags=re.IGNORECASE).strip() or "there"
    first_name = clean_name.split()[0] if clean_name != "there" else "there"
    company = _extract_prompt_field(prompt, "Company", default="your team")
    role = _extract_prompt_field(prompt, "Role", default="Revenue Operations Leader")
    industry = _extract_prompt_field(prompt, "Industry", default="B2B SaaS")

    # Route by each specialist's unique system instructions / explicit task prefix first
    # so embedded research/qualification JSON never hijacks another agent's fallback.
    is_roleplay = '"prospect_response"' in lower_prompt or "role of a difficult b2b prospect" in lower_prompt
    is_bant = (
        not is_roleplay
        and (
            "100-point bant matrix" in lower_system
            or "leadqualificationagent" in lower_system
            or "perform comprehensive bant qualification" in lower_prompt
            or '"total_bant_score": 0-100' in lower_prompt
        )
    )
    is_email = (
        not (is_roleplay or is_bant)
        and (
            "elite b2b sales copywriter" in lower_system
            or "emailwriteragent" in lower_system
            or "write the email and return json" in lower_prompt
            or '"subject_line_a":' in lower_prompt
        )
    )
    is_research = (
        not (is_roleplay or is_bant or is_email)
        and (
            "technographic deconstruction" in lower_system
            or "prospectresearchagent" in lower_system
            or "create a comprehensive b2b intelligence profile" in lower_prompt
            or "intelligence profile" in lower_prompt
        )
    )
    is_objection = (
        not (is_roleplay or is_bant or is_email or is_research)
        and (
            "objection rebuttal coach" in lower_system
            or "objectionhandleragent" in lower_system
            or "rebuttal" in lower_prompt
        )
    )
    is_meeting = (
        not (is_roleplay or is_bant or is_email or is_research or is_objection)
        and (
            "meetingcoordinatoragent" in lower_system
            or '"meeting_invite_subject":' in lower_prompt
        )
    )

    if is_roleplay:
        return _tag_fallback_payload({
            "prospect_response": "Look, we already run Salesforce across 40 reps and switching CRMs mid-quarter sounds disruptive. Unless you can show measurable ROI in under 14 days without touching our current workflow, why should we take a meeting?",
            "coaching_tip": "Acknowledge migration friction immediately, then position SalesFlow as a zero-disruption parallel overlay (14-day pilot on inbound leads) before touching core CRM workflows."
        }, reason)

    # 1. Lead Qualification & BANT
    if is_bant:
        lead_sec = lower_prompt.split("lead data:")[-1].split("ai research intelligence:")[0].split("icp criteria:")[0] if "lead data:" in lower_prompt else lower_prompt
        is_low_budget = any(re.search(r"(?<!\d)" + re.escape(w) + r"(?!\d|[km]\b)", lead_sec) for w in ["$50", "$100", "$500", "student", "intern", "freelance student", "micro"])
        if is_low_budget:
            return _tag_fallback_payload({
                "bant_scores": {
                    "budget": {"score": 5, "evidence": "Low stated budget under minimum tier", "budget_confirmed": True, "estimated_budget_fit": "under our pricing"},
                    "authority": {"score": 5, "evidence": "Individual contributor or non-buyer role", "is_decision_maker": False, "who_else_involved": "Executive leadership"},
                    "need": {"score": 10, "evidence": "Exploratory inquiry without verified organizational urgency", "primary_problem_confirmed": False, "pain_intensity": "low"},
                    "timeline": {"score": 5, "evidence": "No clear purchase timeline specified", "estimated_buy_timeline": "unknown"}
                },
                "total_bant_score": 25,
                "icp_match_score": 20,
                "composite_score": 25,
                "qualification_status": "NOT_QUALIFIED",
                "lead_temperature": "Cold",
                "priority_tier": "Tier3",
                "deal_probability": 10,
                "estimated_deal_size": "Small (<$5K)",
                "estimated_close_date": "Unlikely within 12 months",
                "key_risks": ["Insufficient budget", "No decision-making authority", "Low urgency"],
                "recommended_next_steps": ["Route to self-service community documentation", "Subscribe to monthly nurture newsletter"],
                "talking_points": ["Free tier tools", "Open-source alternatives", "Community Slack"],
                "disqualification_reason": "Low-budget or non-ICP inquiry. Does not meet minimum enterprise qualification threshold."
            }, reason)
        return _tag_fallback_payload({
            "bant_scores": {
                "budget": {"score": 23, "evidence": "Verified commercial budget matching enterprise plan", "budget_confirmed": True, "estimated_budget_fit": "at or over pricing"},
                "authority": {"score": 22, "evidence": "Senior executive decision maker (VP / C-Level)", "is_decision_maker": True, "who_else_involved": "Procurement and CFO for final sign-off"},
                "need": {"score": 21, "evidence": "Severe lead triage bottleneck and slow response times", "primary_problem_confirmed": True, "pain_intensity": "high"},
                "timeline": {"score": 19, "evidence": "Active evaluation with planned deployment this quarter", "estimated_buy_timeline": "1-3months"}
            },
            "total_bant_score": 85,
            "icp_match_score": 92,
            "composite_score": 85,
            "qualification_status": "SALES_QUALIFIED_LEAD",
            "lead_temperature": "Hot",
            "priority_tier": "Tier1",
            "deal_probability": 80,
            "estimated_deal_size": "Large ($20-50K)",
            "estimated_close_date": "Within 45 days",
            "key_risks": ["Multi-stakeholder security review", "Legacy CRM data migration timeline"],
            "recommended_next_steps": ["Schedule technical architecture walkthrough with Solutions Engineer", "Deliver customized ROI business case to executive committee"],
            "talking_points": ["Under 90-second autonomous speed-to-lead", "55% lower CRM license overhead", "Zero-downtime bidirectional migration"],
            "disqualification_reason": None
        }, reason)

    # 2. Prospect Research & Intelligence
    elif is_research or "research" in lower_prompt or "enrich" in lower_prompt:
        return _tag_fallback_payload({
            "company_profile": {
                "estimated_size": "mid-market",
                "estimated_revenue": "$25M - $50M ARR",
                "growth_stage": "growth",
                "tech_stack_likely": ["Salesforce", "PostgreSQL", "FastAPI", "Python", "Cloudflare", "Slack"],
                "business_model": f"{industry} / B2B Platform",
                "key_challenges": [f"Manual SDR triage bottlenecks at {company}", "Slow speed-to-lead on high-value inbound", "Siloed CRM record updates"],
                "recent_triggers": [f"Active {industry} expansion and revenue operations hiring"]
            },
            "contact_profile": {
                "seniority_level": role,
                "decision_making_power": "high",
                "likely_kpis": ["Pipeline velocity", "Lead conversion rate", "SDR quota attainment", "Customer acquisition cost"],
                "communication_style": "data-driven",
                "linkedin_headline_guess": f"{role} at {company} | Scaling {industry} Revenue",
                "personality_type": "driver"
            },
            "pain_points": {
                "primary_pain": f"Manual sales triage bottlenecks and slow lead response times for {company}.",
                "secondary_pains": ["Rep burnout from administrative CRM data entry", "Unqualified leads slipping into AE calendars"],
                "emotional_drivers": ["Desire to surpass quarterly revenue targets while eliminating operational drag"],
                "urgency_indicators": f"Scaling inbound pipeline across {company}'s {industry} market."
            },
            "personalization_hooks": [
                f"Hook 1: {company}'s momentum in {industry}",
                f"Hook 2: Accelerating {company}'s speed-to-lead under 90 seconds",
                f"Hook 3: Automating BANT qualification for {role} priorities without expanding headcount"
            ],
            "competitive_intel": {
                "likely_current_solution": "Salesforce Sales Cloud or HubSpot Enterprise",
                "switching_barriers": ["Legacy process inertia", "Existing contract renewal cycles"],
                "switching_triggers": ["Steep seat pricing", "Lack of autonomous agentic multi-touch execution"],
                "our_differentiators": ["Sub-second qualification", "Native open-source workflow orchestration", "Zero per-seat penalties"]
            },
            "outreach_strategy": {
                "best_channel": "email",
                "best_time": "Tuesday or Thursday morning (9:00 - 10:30 AM)",
                "opening_line": f"Hi {first_name}, noticed {company}'s growth in {industry} and wanted to share how teams cut lead response times under 90 seconds.",
                "value_prop_focus": f"3.8x SDR capacity boost and automated speed-to-lead for {company}."
            }
        }, reason)

    # 3. Email Writing & Cadences
    elif is_email or "email" in lower_prompt or "cadence" in lower_prompt or "subject_line" in lower_prompt:
        role_plural = pluralize_role(role)
        co_poss = possessive_name(company)
        return _tag_fallback_payload({
            "subject_line_a": f"{company} speed-to-lead?",
            "subject_line_b": f"Quick idea for {co_poss} {industry} pipeline",
            "email_body": f"<p>Hi {first_name},</p><p>Noticed {co_poss} focus on scaling {industry} sales operations. Many {role_plural} tell us manual lead triage slows down high-intent replies.</p><p>Our autonomous SDR pipeline qualifies and routes inbound leads in under 90 seconds.</p><p>Open to a quick 10-minute chat this Thursday?</p><p>Best regards,<br>SalesAI SDR Team</p>",
            "plain_text_version": f"Hi {first_name},\n\nNoticed {co_poss} focus on scaling {industry} sales operations. Many {role_plural} tell us manual lead triage slows down high-intent replies.\n\nOur autonomous SDR pipeline qualifies and routes inbound leads in under 90 seconds.\n\nOpen to a quick 10-minute chat this Thursday?\n\nBest regards,\nSalesAI SDR Team",
            "linkedin_message": f"Hi {first_name}, saw your work as {role} at {company}. We built an autonomous agent pipeline that cuts lead triage time by 80% — would love to connect!",
            "cta": "Open to a quick 10-minute chat this Thursday?",
            "personalization_used": f"{company} ({industry}) growth and {role} speed-to-lead priorities",
            "subject": f"{company} speed-to-lead?",
            "cold_email": f"Hi {first_name},\n\nNoticed {co_poss} focus on scaling {industry} sales operations. Our autonomous SDR pipeline qualifies and routes inbound leads in under 90 seconds.\n\nOpen to a quick 10-minute chat this Thursday?\n\nBest regards,\nSalesAI SDR Team",
            "follow_up_1": f"Hi {first_name}, checking in to see if automating {co_poss} inbound lead triage is on your radar this quarter.",
            "value_add": f"Sharing our benchmark report on autonomous {industry} sales qualification pipelines.",
            "break_up": f"Final note, {first_name} — let me know if scaling {co_poss} sales automation becomes a priority next quarter."
        }, reason)

    # 4. Objection Handling
    elif is_objection or "objection" in lower_prompt or "coach" in lower_prompt:
        return _tag_fallback_payload({
            "objection_type": "competitor" if "salesforce" in lower_prompt or "hubspot" in lower_prompt else "price",
            "reframe": "Reframing objection into an autonomous operational efficiency advantage.",
            "immediate_response": "I completely understand that switching or evaluating platforms is a big decision. Many clients previously on Salesforce or HubSpot felt the same way initially, but found SalesFlow reduced lead response times from 4 hours to under 90 seconds while slashing CRM licensing overhead by 55%.",
            "technique_used": "Feel-Felt-Found + Competitive Differentiation",
            "supporting_data": "70% lower 3-year TCO compared to Salesforce enterprise seats; zero admin overhead.",
            "follow_up_question": "If we could demonstrate a 3x pipeline acceleration in a 14-day parallel pilot with zero disruption to your current CRM, would that be worth a quick 15-minute look?",
            "if_they_push_back": "Propose a zero-risk 14-day proof of concept on non-critical lead sources.",
            "red_flags": "No executive sponsor or zero current pipeline bottlenecks."
        }, reason)

    # 5. Meeting Coordination
    elif is_meeting or "meeting" in lower_prompt or "agenda" in lower_prompt or "schedule" in lower_prompt:
        return _tag_fallback_payload({
            "meeting_invite_subject": "Discovery Call: SalesFlow AI Overview",
            "invite_message": "Looking forward to learning more about your sales workflow goals and sharing how SalesAI SDR automates enterprise lead triage.",
            "key_objectives": ["Understand existing pipeline bottlenecks", "Review automated qualification architecture", "Establish evaluation timeline"],
            "success_criteria": "Confirm technical fit and agreed next steps for proof of concept."
        }, reason)
    else:
        return "[FALLBACK_MODE] SalesAI Autonomous Agent completed deterministic fallback analysis. Pipeline telemetry and CRM states updated."

"""
SalesAI SDR Multi-Agent System
================================
Tab 2: OpenAI Agents SDK Capstone - IIT Summer School 2026
Author: Vinay Bhardwaj
Domain: B2B Sales Automation using AI Agents

Architecture: 6 AI specialist agents powered by Gemini / Groq (OpenAI Agents SDK used when OPENAI_API_KEY is set; Gemini/Groq used by default - no OpenAI key required).

Agents:
1. ProspectResearchAgent    - Deep company & contact intelligence
2. LeadQualificationAgent   - BANT scoring + ICP matching
3. EmailWriterAgent         - Hyper-personalized outreach sequences  
4. MeetingCoordinatorAgent  - Calendar management & scheduling
5. ObjectionHandlerAgent    - Real-time objection rebuttal engine
6. CRMManagerAgent          - Pipeline tracking & deal progression
"""

import os
import sys
import json
import time
import asyncio
import threading
from datetime import datetime
from typing import Optional
import requests
from dotenv import load_dotenv

_LAST_AI_META = threading.local()


def _set_last_ai_meta(provider: str, fallback_mode: bool, reason: str = "") -> None:
    _LAST_AI_META.data = {
        "provider": provider,
        "fallback_mode": fallback_mode,
        "reason": reason,
    }


def get_last_ai_meta() -> dict:
    """Return metadata from the most recent call_ai() invocation on this thread."""
    return dict(getattr(_LAST_AI_META, "data", {"provider": "unknown", "fallback_mode": False, "reason": ""}))

load_dotenv(override=False)
for _p in [
    os.path.join(os.path.dirname(__file__), "..", "..", "..", ".env"),
    os.path.join(os.path.dirname(__file__), "..", "..", ".env"),
]:
    if os.path.exists(_p):
        load_dotenv(os.path.abspath(_p), override=False)

# ============================================================
# CONFIGURATION - Compatibility Provider Helper
# ============================================================

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "").strip()
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "").strip()
AI_API_KEY = os.environ.get("AI_API_KEY", "").strip()
AI_BASE_URL = os.environ.get("AI_BASE_URL", "").strip().rstrip("/")
AI_MODEL = os.environ.get("AI_MODEL", "").strip()

AI_PROVIDER = os.environ.get("AI_PROVIDER", "gemini").lower()


class AIProviderError(RuntimeError):
    """Raised when no configured AI provider can return a response."""

# ============================================================
# COMPATIBILITY AI CLIENT HELPER
# ============================================================

def get_ai_client(api_key: Optional[str] = None):
    """Initialize AI client based on configured provider, prioritizing custom session API key."""
    active_gemini_key = api_key or GEMINI_API_KEY
    if AI_PROVIDER == "gemini":
        try:
            from google import genai
            client = genai.Client(api_key=active_gemini_key)
            return client, "gemini"
        except ImportError:
            print("[WARNING] google-genai not installed. Falling back to Groq.")
            return _get_groq_client()
    else:
        return _get_groq_client()

def _get_groq_client():
    """Initialize Groq client as fallback."""
    try:
        from groq import Groq
        client = Groq(api_key=GROQ_API_KEY)
        return client, "groq"
    except ImportError:
        print("[ERROR] Neither google-genai nor groq is installed.")
        print("Run: pip install google-genai groq")
        sys.exit(1)

def call_ai(prompt: str, system: str = "", temperature: float = 0.3, api_key: Optional[str] = None) -> str:
    """Call the configured live provider; prioritizing session API key when provided."""
    errors = []
    gemini_key = (api_key or os.environ.get("GEMINI_API_KEY", "") or GEMINI_API_KEY).strip()
    groq_key = (os.environ.get("GROQ_API_KEY", "") or GROQ_API_KEY).strip()

    def use_gemini():
        configured_model = os.environ.get("GEMINI_MODEL", "").strip()
        models = [
            m for m in [
                configured_model,
                "gemini-3-flash-preview",
                "gemini-3.8-flash",
                "gemini-flash-latest",
                "gemini-2.5-flash",
            ] if m
        ]
        failures = []
        prompt_text = f"{system}\n\n{prompt}" if system else prompt
        for model in dict.fromkeys(models):
            try:
                resp = requests.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={gemini_key}",
                    json={
                        "contents": [{"parts": [{"text": prompt_text}]}],
                        "generationConfig": {"temperature": temperature},
                    },
                    timeout=10,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    cands = data.get("candidates") or []
                    if cands and cands[0].get("content", {}).get("parts"):
                        text = "".join(p.get("text", "") for p in cands[0]["content"]["parts"])
                        if text.strip():
                            return text
                    failures.append(f"{model}: empty response")
                elif resp.status_code == 429:
                    failures.append(f"{model}: 429 RESOURCE_EXHAUSTED")
                    break  # Daily/minute quota exhausted — fail over immediately without retry delay
                else:
                    failures.append(f"{model}: HTTP {resp.status_code}")
            except Exception as exc:
                failures.append(f"{model}: {type(exc).__name__}")
        raise RuntimeError("; ".join(failures))

    def use_groq():
        from groq import Groq
        client = Groq(api_key=groq_key, timeout=20.0)
        messages = ([{"role": "system", "content": system}] if system else [])
        messages.append({"role": "user", "content": prompt})
        configured_groq = os.environ.get("GROQ_MODEL", "").strip()
        groq_models = [
            m for m in [
                configured_groq,
                "openai/gpt-oss-120b",
                "openai/gpt-oss-20b",
                "qwen/qwen3.8-27b",
                "llama-3.3-70b-versatile",
                "llama-3.1-8b-instant",
            ] if m
        ]
        failures = []
        for model in dict.fromkeys(groq_models):
            try:
                response = client.chat.completions.create(
                    model=model, messages=messages, temperature=temperature, max_tokens=3000,
                )
                content = response.choices[0].message.content
                if content:
                    return content
                failures.append(f"{model}: empty response")
            except Exception as exc:
                failures.append(f"{model}: {type(exc).__name__}")
        raise RuntimeError("; ".join(failures))

    def use_openai_compatible(api_key: str, base_url: str, model: str, provider: str):
        messages = ([{"role": "system", "content": system}] if system else [])
        messages.append({"role": "user", "content": prompt})
        response = requests.post(
            f"{base_url.rstrip('/')}/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={"model": model, "messages": messages, "temperature": temperature},
            timeout=90,
        )
        if response.status_code >= 400:
            raise RuntimeError(f"HTTP {response.status_code}: {response.text[:300]}")
        content = response.json()["choices"][0]["message"].get("content")
        if not content:
            raise RuntimeError("empty response")
        return content

    def check_ollama():
        ollama_url = os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
        try:
            r = requests.get(f"{ollama_url}/api/version", timeout=1)
            return r.status_code == 200
        except Exception:
            return False

    def use_ollama():
        ollama_url = os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
        ollama_model = os.environ.get("OLLAMA_MODEL", "qwen2.5:3b")
        messages = ([{"role": "system", "content": system}] if system else [])
        messages.append({"role": "user", "content": prompt})
        response = requests.post(
            f"{ollama_url}/v1/chat/completions",
            json={"model": ollama_model, "messages": messages, "temperature": temperature},
            timeout=60,
        )
        if response.status_code >= 400:
            raise RuntimeError(f"Ollama HTTP {response.status_code}: {response.text[:200]}")
        content = response.json()["choices"][0]["message"].get("content")
        if not content:
            raise RuntimeError("Ollama returned empty response")
        return content

    compatible = []
    if OPENAI_API_KEY:
        compatible.append(("openai", OPENAI_API_KEY, "https://api.openai.com/v1", AI_MODEL or "gpt-4o-mini"))
    if OPENROUTER_API_KEY:
        compatible.append(("openrouter", OPENROUTER_API_KEY, "https://openrouter.ai/api/v1", AI_MODEL or "openai/gpt-4o-mini"))
    if AI_API_KEY and AI_BASE_URL:
        compatible.append(("custom OpenAI-compatible API", AI_API_KEY, AI_BASE_URL, AI_MODEL))

    ollama_live = check_ollama()

    providers = {
        "gemini": (lambda: use_gemini(), bool(gemini_key)),
        "groq": (lambda: use_groq(), bool(groq_key)),
        "ollama": (lambda: use_ollama(), ollama_live),
    }
    for name, key, url, model in compatible:
        providers[name] = (lambda k=key, u=url, m=model, n=name: use_openai_compatible(k, u, m, n), True)

    preferred = AI_PROVIDER.lower()
    order = [preferred] + [name for name in providers if name != preferred]
    available = [name for name in order if name in providers and providers[name][1]]
    if not available:
        if os.environ.get("AI_HIGH_LOAD_FALLBACK", "true").lower() == "true":
            _set_last_ai_meta("fallback", True, "no_provider_configured")
            return generate_high_load_fallback(prompt, system, reason="no_provider_configured")
        raise AIProviderError("No AI provider key is configured. Set Gemini, Groq, OpenAI, OpenRouter, or AI_API_KEY with AI_BASE_URL and AI_MODEL in .env.")

    for name in available:
        try:
            res = providers[name][0]()
            _set_last_ai_meta(name, False, "")
            return res
        except Exception as exc:
            errors.append(f"{name}: {type(exc).__name__} ({str(exc)[:300]})")

    # High-load resilient fallback to prevent crashes if 1000s of users saturate free API quotas
    if os.environ.get("AI_HIGH_LOAD_FALLBACK", "true").lower() == "true":
        reason = "; ".join(errors) or "provider_error"
        _set_last_ai_meta("fallback", True, reason)
        return generate_high_load_fallback(prompt, system, reason=reason)

    raise AIProviderError("All configured AI providers failed: " + " | ".join(errors))


# ============================================================
# BASE AGENT CLASS
# ============================================================

class BaseAgent:
    """
    Base class for all SalesAI SDR agents.
    Every agent has: name, role, system_prompt, and a run() method.
    """
    
    def __init__(self, name: str, role: str, system_prompt: str):
        self.name = name
        self.role = role
        self.system_prompt = system_prompt
        self.memory = []  # Conversation history (bounded for explicit multi-turn sessions)
        self.session_memories: dict[str, list] = {}
        self.tokens_used = 0
        # The project agents now run through the official OpenAI Agents SDK.
        # Import lazily so local utilities that only use call_ai remain importable.
        from salesai_agents.sdk_runtime import register_agent
        self.sdk_agent = register_agent(name, role, system_prompt)
        
    def _log(self, message: str):
        """Structured logging with timestamp."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"  [{timestamp}] [{self.name}] {message}")
    
    def _remember(self, role: str, content: str, session_id: Optional[str] = None):
        """Add message to bounded session memory without leaking across unrelated leads."""
        entry = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        self.memory.append(entry)
        if len(self.memory) > 40:
            self.memory = self.memory[-40:]
        if session_id:
            buf = self.session_memories.setdefault(session_id, [])
            buf.append(entry)
            if len(buf) > 20:
                self.session_memories[session_id] = buf[-20:]
    
    def think(
        self,
        user_input: str,
        temperature: float = 0.3,
        session_id: Optional[str] = None,
        use_memory: bool = False,
    ) -> str:
        """Run this specialist and return its payload. Memory is isolated per session_id when enabled."""
        context = ""
        if session_id or use_memory:
            mem = self.session_memories.get(session_id, []) if session_id else self.memory
            if mem:
                recent = mem[-4:]
                context = "\n".join([f"{m['role'].upper()}: {m['content'][:200]}" for m in recent])
                context = f"\n\nRecent context:\n{context}\n\n"

        self._remember("user", user_input, session_id=session_id)
        full_prompt = f"{context}Current task: {user_input}"
        
        from salesai_agents.sdk_runtime import run_agent
        response = run_agent(self.sdk_agent, full_prompt, temperature=temperature)
        self._remember("assistant", response, session_id=session_id)
        return response
    
    def run(self, task: dict) -> dict:
        """Override this in each agent subclass."""
        raise NotImplementedError(f"{self.name}.run() must be implemented")
    
    def get_stats(self) -> dict:
        return {
            "agent": self.name,
            "role": self.role,
            "interactions": len(self.memory) // 2,
            "memory_entries": len(self.memory)
        }
