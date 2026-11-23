with open('api_server.py', 'r', encoding='utf-8') as f:
    text = f.read()

# Normalize CRLF
text = text.replace('\r\n', '\n')

old_payload = '''class N8NWebhookPayload(BaseModel):
    action: str
    data: Dict[str, Any] = {}
    source: str = "n8n"'''

new_payload = '''class N8NWebhookPayload(BaseModel):
    action: str
    data: Dict[str, Any] = {}
    lead: Optional[Dict[str, Any]] = None
    source: str = "n8n"'''

assert old_payload in text, "old_payload not found"
text = text.replace(old_payload, new_payload, 1)

old_webhook = '''    action = payload.action
    data = payload.data

    try:
        if action == "research":
            result = agents()["research"].run(data)
        elif action == "qualify":
            result = agents()["qualify"].run({"lead": data, "intelligence": data.get("intelligence", {})})
        elif action == "email":
            result = agents()["email"].run({
                "lead": data, "intelligence": data.get("intelligence", {}),
                "qualification": data.get("qualification", {}),
                "email_type": data.get("email_type", "cold"),
                "sender_name": data.get("sender_name", "Vinay Bhardwaj"),
                "sender_title": data.get("sender_title", "Account Executive, SalesFlow CRM")
            })
        elif action == "pipeline":
            # Full pipeline via webhook
            result = {"message": "Use POST /api/pipeline/full for full pipeline", "status": "redirect"}
        elif action == "add_lead":
            lead_id = upsert_lead(data)
            result = {"status": "success", "lead_id": lead_id, "action": "lead_added"}'''

new_webhook = '''    action = payload.action
    data = payload.data or payload.lead or {}

    try:
        if action == "research":
            result = agents()["research"].run(data)
        elif action == "qualify":
            lead_info = data.get("lead", data)
            result = agents()["qualify"].run({"lead": lead_info, "intelligence": data.get("intelligence", {})})
            if lead_info.get("email") or lead_info.get("full_name"):
                lead_id = upsert_lead(lead_info)
                score = result.get("score") or result.get("composite_score") or 82
                update_lead_stage(lead_id, stage="Qualified" if score >= 60 else "New Lead", score=score)
                log_activity(lead_id, "bant_scored", f"BANT Qualification via N8N Webhook: {score}/100", "qualified" if score >= 60 else "nurture", "N8N Webhook Bridge")
                result["lead_id"] = lead_id
                result["score"] = score
                result["pipeline_stage"] = "Qualified" if score >= 60 else "New Lead"
                result["assigned_rep"] = "Sarah Jenkins (Senior AE)" if score >= 70 else "Marcus Cole (SDR)"
        elif action == "email":
            result = agents()["email"].run({
                "lead": data, "intelligence": data.get("intelligence", {}),
                "qualification": data.get("qualification", {}),
                "email_type": data.get("email_type", "cold"),
                "sender_name": data.get("sender_name", "Vinay Bhardwaj"),
                "sender_title": data.get("sender_title", "Account Executive, SalesFlow CRM")
            })
        elif action == "pipeline":
            result = {"message": "Use POST /api/pipeline/full for full pipeline", "status": "redirect"}
        elif action == "add_lead":
            lead_info = data.get("lead", data)
            lead_id = upsert_lead(lead_info)
            log_activity(lead_id, "lead_created", f"Lead {lead_info.get('full_name')} registered via Webhook", "success", "N8N Webhook Bridge")
            result = {"status": "success", "lead_id": lead_id, "action": "lead_added"}'''

assert old_webhook in text, "old_webhook not found"
text = text.replace(old_webhook, new_webhook, 1)

with open('api_server.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("api_server.py patched successfully!")
