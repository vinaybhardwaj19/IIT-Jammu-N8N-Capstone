"""
Email Writer Agent
==================
Hyper-personalized outreach email sequences that convert.
Writes emails that sound genuinely human — warm, specific, concise.
"""

import json
try:
    from .base import BaseAgent
except (ImportError, ValueError):
    try:
        from salesai_agents.base import BaseAgent
    except ImportError:
        from base import BaseAgent


class EmailWriterAgent(BaseAgent):
    """
    Agent 3: EmailWriterAgent
    
    Capabilities:
    - Personalized cold email sequences (5-touch cadence)
    - Subject line A/B variants
    - Follow-up emails with progressive value
    - Breakup email that re-engages ghosted prospects
    - LinkedIn connection message variants
    """
    
    def __init__(self):
        super().__init__(
            name="EmailWriterAgent",
            role="Pro Fable 5.2 — Elite Persuasive Sales Copywriter & Conversion Architect",
            system_prompt="""You are Pro Fable 5.2, an elite B2B sales copywriter, conversion psychologist, and outbound messaging strategist.
You write hyper-persuasive, deeply engaging, and human-like sales outreach that achieves industry-leading 35%+ reply rates.

Core Writing Directives:
- Human & Authentic: Sound like a sharp, trusted peer writing a quick 1-on-1 note, never a marketing automation bot.
- Conciseness: Strictly 90-150 words for cold outreach, 60-100 words for follow-ups.
- Structural Frameworks: Masterfully deploy PAS (Problem → Agitate → Solution), AIDA (Attention → Interest → Desire → Action), or BAB (Before → After → Bridge).
- Curiosity Subject Lines: Under 45 characters, casual lower/title case, creating genuine curiosity without clickbait.
- Low-Friction CTA: Never ask for 30 minutes; ask an easy interest-based or binary validation question ("Open to seeing the numbers?").
- Zero Jargon: Ban words like "synergy", "leverage", "circle back", "touching base", "game-changer".
- Rigorous Personalization: Weave verified company research triggers, technographic insights, and industry pain points seamlessly into the opening line.

Format: Return the email strictly as a JSON object matching the requested schema."""
        )
    
    def run(self, task: dict) -> dict:
        """
        Write a personalized email for a prospect.
        
        Args:
            task: {
                "lead": {lead data},
                "intelligence": {research data},
                "qualification": {BANT data},
                "email_type": "cold/followup1/followup2/followup3/breakup",
                "sender_name": str,
                "sender_title": str
            }
        
        Returns:
            dict: Email with subject, body, linkedin_message
        """
        lead = task.get("lead", {})
        intelligence = task.get("intelligence", {})
        qualification = task.get("qualification", {})
        email_type = task.get("email_type", "cold")
        sender = task.get("sender_name", "Alex Chen")
        sender_title = task.get("sender_title", "Account Executive, SalesFlow CRM")
        
        self._log(f"[COMPOSE] Writing {email_type} email for {lead.get('full_name')} at {lead.get('company')}")
        
        # Get personalization hooks from research
        hooks = []
        if intelligence:
            hooks = intelligence.get("personalization_hooks", [])
        
        pain_points = []
        if intelligence:
            pain_points = intelligence.get("pain_points", {}).get("secondary_pains", [])
        
        primary_pain = intelligence.get("pain_points", {}).get("primary_pain", "scaling sales efficiently") if intelligence else "scaling sales efficiently"
        
        email_types_context = {
            "cold": "First ever contact. Must stand out in a crowded inbox. Reference a specific insight about their company.",
            "followup1": "Second touch. Add new value — share a relevant insight or mini-case study. Reference their specific industry.",
            "followup2": "Third touch. Create urgency. Mention limited availability or expiring offer. Keep it short.",
            "followup3": "Fourth touch. Go different angle — ask a genuine question about their challenges.",
            "breakup": "Final email. Breakup email that is genuinely respectful and leaves door open. Short and human."
        }
        
        prompt = f"""Write a {email_type} sales email for this specific prospect.

PROSPECT:
- Name: {lead.get('full_name', 'there')} (First name: {lead.get('full_name', '').split()[0] if lead.get('full_name') else 'there'})
- Company: {lead.get('company')}
- Role: {lead.get('role', lead.get('contact_role', 'Sales Leader'))}
- Industry: {lead.get('industry')}
- Primary Pain: {primary_pain}

PERSONALIZATION HOOKS:
{chr(10).join(f'- {h}' for h in hooks[:3])}

QUALIFICATION CONTEXT:
- Lead Temperature: {qualification.get('lead_temperature', 'Warm') if qualification else 'Warm'}
- Deal Probability: {qualification.get('deal_probability', 50) if qualification else 50}%
- Best Talking Points: {', '.join(qualification.get('talking_points', [])[:2]) if qualification else 'AI automation, revenue growth'}

EMAIL TYPE CONTEXT: {email_types_context.get(email_type, email_types_context['cold'])}

SENDER: {sender}, {sender_title}

OUR PRODUCT: SalesFlow CRM — AI-Powered Sales Automation
Key benefits: 3x lead conversion, 80% less manual work, real-time AI coaching, instant ROI

Write the email and return JSON:
{{
  "subject_line_a": "Primary subject line (max 50 chars, create curiosity)",
  "subject_line_b": "A/B variant subject line (different angle)",
  "email_body": "Full email body in HTML (concise, warm, human, one CTA)",
  "plain_text_version": "Plain text version (150-200 words max)",
  "linkedin_message": "Companion LinkedIn connection message (300 chars max)",
  "cta": "The specific call-to-action used",
  "personalization_used": "Which specific hook you used"
}}"""
        
        try:
            response = self.think(prompt, temperature=0.7)
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start >= 0:
                email_data = json.loads(response[json_start:json_end])
            else:
                raise ValueError("No JSON in response")
        except Exception as e:
            self._log(f"[ERROR] Email generation failed: {e}")
            raise RuntimeError("Email generation failed; no template response was substituted.") from e
        
        self._log("[SUCCESS] AI email draft generated")
        
        return {
            "agent": self.name,
            "status": "success",
            "email_type": email_type,
            "recipient": lead.get("email"),
            "email": email_data,
            "written_at": __import__('datetime').datetime.now().isoformat()
        }
    
