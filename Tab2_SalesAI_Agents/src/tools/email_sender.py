"""
Email Sender Tool
=================
Real SMTP email sending with:
- Gmail / Outlook / custom SMTP support
- Ethereal Email test sandbox support (with live web viewer)
- HTML + plain text multipart
- Email tracking concept
- Template rendering
- Batch sending with rate limiting
"""

import hashlib
import hmac
import html
import os
import re
import smtplib
import socket
import ssl
import bleach
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from typing import Optional, Dict, List, Any
from dotenv import load_dotenv

load_dotenv()
# Also search parent directories for .env
for _p in [
    os.path.join(os.path.dirname(__file__), "..", "..", "..", ".env"),
    os.path.join(os.path.dirname(__file__), "..", "..", ".env"),
]:
    if os.path.exists(_p):
        load_dotenv(os.path.abspath(_p))

def get_smtp_config() -> Dict:
    """Return active email transport configuration dynamically from environment (Brevo / Apps Script / SendGrid / SMTP)."""
    host = os.getenv("SMTP_HOST", "smtp.ethereal.email").strip()
    try:
        port = int(os.getenv("SMTP_PORT", "587"))
    except ValueError:
        port = 587
    user = os.getenv("SMTP_USER", "").strip()
    password = os.getenv("SMTP_PASSWORD", "").strip()
    from_name = os.getenv("SMTP_FROM_NAME", "Vinay Bhardwaj | SalesFlow AI").strip()
    sendgrid_key = os.getenv("SENDGRID_API_KEY", "").strip()
    sendgrid_from = (os.getenv("SENDGRID_FROM_EMAIL") or user or "salesflow@salesflow-ai.app").strip()
    brevo_key = os.getenv("BREVO_API_KEY", "").strip()
    brevo_from = (os.getenv("BREVO_FROM_EMAIL") or user or sendgrid_from).strip()
    apps_script_url = os.getenv("GMAIL_APPS_SCRIPT_URL", "").strip()
    admin_email = os.getenv("ADMIN_EMAIL", "").strip()
    smtp_enabled = bool(user and password)
    sendgrid_enabled = bool(sendgrid_key and sendgrid_from)
    brevo_enabled = bool(brevo_key and brevo_from)
    apps_script_enabled = bool(apps_script_url)
    transport = (
        "sendgrid" if sendgrid_enabled else
        "brevo" if brevo_enabled else
        "apps_script" if apps_script_enabled else
        ("smtp" if smtp_enabled else "sandbox")
    )
    return {
        "host": host,
        "port": port,
        "user": user,
        "password": password,
        "from_name": from_name,
        "sendgrid_key": sendgrid_key,
        "sendgrid_from": sendgrid_from,
        "sendgrid_enabled": sendgrid_enabled,
        "brevo_key": brevo_key,
        "brevo_from": brevo_from,
        "brevo_enabled": brevo_enabled,
        "apps_script_url": apps_script_url,
        "apps_script_enabled": apps_script_enabled,
        "smtp_enabled": smtp_enabled,
        "admin_email": admin_email,
        "enabled": brevo_enabled or apps_script_enabled or sendgrid_enabled or smtp_enabled,
        "transport": transport,
    }


# Initial exported constants
_cfg = get_smtp_config()
SMTP_HOST     = _cfg["host"]
SMTP_PORT     = _cfg["port"]
SMTP_USER     = _cfg["user"]
SMTP_PASSWORD = _cfg["password"]
SMTP_FROM_NAME= _cfg["from_name"]
SMTP_ENABLED  = _cfg["enabled"]


def can_send_email() -> bool:
    """Check if SendGrid or SMTP is configured."""
    return get_smtp_config()["enabled"]


def _send_via_brevo(
    to_email: str,
    subject: str,
    full_html: str,
    plain_text: str,
    from_name: str,
    from_email: str,
    api_key: str,
    reply_to: str = "",
    cc: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Send email via Brevo v3 HTTPS API (port 443, 300 free emails/day — works on Render Free Tier)."""
    payload: Dict[str, Any] = {
        "sender": {"name": from_name, "email": from_email},
        "to": [{"email": to_email}],
        "subject": subject,
        "htmlContent": full_html,
    }
    if plain_text:
        payload["textContent"] = plain_text
    if reply_to:
        payload["replyTo"] = {"email": reply_to, "name": from_name}
    if cc:
        payload["cc"] = [{"email": addr} for addr in cc if addr]
    try:
        resp = requests.post(
            "https://api.brevo.com/v3/smtp/email",
            headers={"api-key": api_key, "Content-Type": "application/json", "Accept": "application/json"},
            json=payload,
            timeout=12,
        )
        if resp.status_code in (200, 201, 202):
            data = resp.json() if resp.text else {}
            return {
                "success": True,
                "transport": "brevo",
                "message_id": data.get("messageId", f"brevo-{int(datetime.now().timestamp())}"),
                "sent_to": to_email,
                "subject": subject,
                "sender": f"{from_name} <{from_email}>",
                "host": "api.brevo.com",
                "sent_at": datetime.now().isoformat(),
                "status": "LIVE_DELIVERED_BREVO",
            }
        return {
            "success": False,
            "transport": "brevo",
            "error": f"Brevo HTTP {resp.status_code}: {resp.text[:200]}",
            "sent_at": datetime.now().isoformat(),
        }
    except Exception as exc:
        return {
            "success": False,
            "transport": "brevo",
            "error": f"Brevo transport error: {exc}",
            "sent_at": datetime.now().isoformat(),
        }


def _send_via_apps_script(
    to_email: str,
    subject: str,
    full_html: str,
    plain_text: str,
    from_name: str,
    script_url: str,
    reply_to: str = "",
) -> Dict[str, Any]:
    """Send email via Google Apps Script Gmail Web App relay over HTTPS (port 443)."""
    try:
        resp = requests.post(
            script_url,
            json={
                "to": to_email,
                "subject": subject,
                "htmlBody": full_html,
                "body": plain_text or subject,
                "name": from_name,
                "replyTo": reply_to,
            },
            timeout=15,
            allow_redirects=True,
        )
        if resp.status_code == 200:
            try:
                body_json = resp.json()
            except Exception:
                body_json = None
            is_ok = isinstance(body_json, dict) and (
                body_json.get("ok") is True
                or body_json.get("sent") is True
                or str(body_json.get("status", "")).lower() in ("ok", "sent", "success")
            )
            if is_ok:
                return {
                    "success": True,
                    "transport": "apps_script",
                    "message_id": f"gas-{int(datetime.now().timestamp())}",
                    "sent_to": to_email,
                    "subject": subject,
                    "sender": from_name,
                    "host": "script.google.com",
                    "sent_at": datetime.now().isoformat(),
                    "status": "LIVE_DELIVERED_GMAIL_HTTPS",
                }
            detail = (
                body_json.get("error") if isinstance(body_json, dict) else resp.text[:200]
            ) or "Apps Script returned HTTP 200 without ok:true confirmation (possible login page or quota error)"
            return {
                "success": False,
                "transport": "apps_script",
                "error": f"Apps Script delivery unconfirmed: {detail}",
                "sent_at": datetime.now().isoformat(),
            }
        return {
            "success": False,
            "transport": "apps_script",
            "error": f"Apps Script HTTP {resp.status_code}: {resp.text[:200]}",
            "sent_at": datetime.now().isoformat(),
        }
    except Exception as exc:
        return {
            "success": False,
            "transport": "apps_script",
            "error": f"Apps Script transport error: {exc}",
            "sent_at": datetime.now().isoformat(),
        }


def _send_via_sendgrid(
    to_email: str,
    subject: str,
    full_html: str,
    plain_text: str,
    from_name: str,
    from_email: str,
    api_key: str,
    reply_to: str = "",
    cc: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Send email via SendGrid v3 REST API (100 free emails/day, reliable across cloud hosts)."""
    personalization: Dict[str, Any] = {"to": [{"email": to_email}]}
    if cc:
        personalization["cc"] = [{"email": addr} for addr in cc if addr]
    content = []
    if plain_text:
        content.append({"type": "text/plain", "value": plain_text})
    content.append({"type": "text/html", "value": full_html})

    payload: Dict[str, Any] = {
        "personalizations": [personalization],
        "from": {"email": from_email, "name": from_name},
        "subject": subject,
        "content": content,
    }
    if reply_to:
        payload["reply_to"] = {"email": reply_to}

    try:
        resp = requests.post(
            "https://api.sendgrid.com/v3/mail/send",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=12,
        )
        if resp.status_code in (200, 202):
            msg_id = resp.headers.get("X-Message-Id", f"sg-{int(datetime.now().timestamp())}")
            return {
                "success": True,
                "transport": "sendgrid",
                "message_id": msg_id,
                "sent_to": to_email,
                "subject": subject,
                "sender": f"{from_name} <{from_email}>",
                "host": "api.sendgrid.com",
                "sent_at": datetime.now().isoformat(),
                "status": "LIVE_DELIVERED_SENDGRID",
            }
        return {
            "success": False,
            "transport": "sendgrid",
            "error": f"SendGrid HTTP {resp.status_code}: {resp.text[:200]}",
            "sent_at": datetime.now().isoformat(),
        }
    except Exception as exc:
        return {
            "success": False,
            "transport": "sendgrid",
            "error": f"SendGrid transport error: {exc}",
            "sent_at": datetime.now().isoformat(),
        }


def send_email(
    to_email: str,
    subject: str,
    html_body: str,
    plain_text: str = "",
    from_name: str = "",
    reply_to: str = "",
    cc: Optional[List[str]] = None,
    attachments: Optional[List[str]] = None,
    respect_opt_out: bool = True,
) -> Dict:
    """Send a real email via SendGrid/Brevo/Apps Script or SMTP TLS/SSL, honoring opt-out Do-Not-Contact consent."""
    cfg = get_smtp_config()
    if not _validate_email(to_email):
        return {"success": False, "error": f"Invalid email address: {to_email}"}

    if respect_opt_out:
        try:
            from tools.crm_database import is_email_unsubscribed
            if is_email_unsubscribed(to_email):
                return {
                    "success": False,
                    "blocked": True,
                    "transport": "opt_out_guard",
                    "status": "BLOCKED_UNSUBSCRIBED",
                    "error": f"Recipient '{to_email}' has unsubscribed (Do-Not-Contact).",
                    "sent_at": datetime.now().isoformat(),
                }
        except Exception:
            pass

    if not cfg["enabled"]:
        return {
            "success": True,
            "simulated": True,
            "transport": "sandbox",
            "message_id": f"sandbox-msg-{int(datetime.now().timestamp())}",
            "sent_to": to_email,
            "subject": subject,
            "sender": f"{from_name or cfg['from_name']} <sandbox@salesflow-crm.com>",
            "sent_at": datetime.now().isoformat(),
            "status": "SANDBOX_SPOOL_OK (Configure SENDGRID_API_KEY or SMTP_USER/SMTP_PASSWORD for live relay)",
        }

    full_html = _wrap_html_template(html_body, subject, recipient_email=to_email)

    # Primary HTTPS APIs (port 443 — bypasses cloud outbound SMTP port blocks on Render Free Tier)
    if cfg["sendgrid_enabled"] and not attachments:
        sg_res = _send_via_sendgrid(
            to_email=to_email,
            subject=subject,
            full_html=full_html,
            plain_text=plain_text,
            from_name=from_name or cfg["from_name"],
            from_email=cfg["sendgrid_from"],
            api_key=cfg["sendgrid_key"],
            reply_to=reply_to or cfg["sendgrid_from"],
            cc=cc,
        )
        if sg_res.get("success") or (not cfg["brevo_enabled"] and not cfg["apps_script_enabled"] and not cfg["smtp_enabled"]):
            return sg_res

    if cfg["brevo_enabled"] and not attachments:
        brevo_res = _send_via_brevo(
            to_email=to_email,
            subject=subject,
            full_html=full_html,
            plain_text=plain_text,
            from_name=from_name or cfg["from_name"],
            from_email=cfg["brevo_from"],
            api_key=cfg["brevo_key"],
            reply_to=reply_to or cfg["brevo_from"],
            cc=cc,
        )
        if brevo_res.get("success") or (not cfg["apps_script_enabled"] and not cfg["smtp_enabled"]):
            return brevo_res

    if cfg["apps_script_enabled"] and not attachments:
        gas_res = _send_via_apps_script(
            to_email=to_email,
            subject=subject,
            full_html=full_html,
            plain_text=plain_text,
            from_name=from_name or cfg["from_name"],
            script_url=cfg["apps_script_url"],
            reply_to=reply_to or cfg["user"],
        )
        if gas_res.get("success") or not cfg["smtp_enabled"]:
            return gas_res

    if not cfg["smtp_enabled"]:
        if attachments:
            return {
                "success": False,
                "error": "Email attachments require SMTP_USER/SMTP_PASSWORD; active HTTPS email transport does not support file attachments.",
            }
        return {"success": False, "error": "Configured HTTPS email transport failed and SMTP fallback is not set."}

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"]    = f"{from_name or cfg['from_name']} <{cfg['user']}>"
        msg["To"]      = to_email
        if reply_to:
            msg["Reply-To"] = reply_to
        if cc:
            msg["Cc"] = ", ".join(cc)

        # Attach plain text first, HTML second (email clients prefer last attachment)
        if plain_text:
            msg.attach(MIMEText(plain_text, "plain", "utf-8"))
        msg.attach(MIMEText(full_html, "html", "utf-8"))

        # File attachments
        if attachments:
            for path in attachments:
                if os.path.exists(path):
                    with open(path, "rb") as f:
                        part = MIMEBase("application", "octet-stream")
                        part.set_payload(f.read())
                    encoders.encode_base64(part)
                    part.add_header("Content-Disposition", f'attachment; filename="{os.path.basename(path)}"')
                    msg.attach(part)

        # Send via SMTP with TLS / SSL
        context = ssl.create_default_context()
        host = cfg["host"]
        port = cfg["port"]
        user = cfg["user"]
        password = cfg["password"]

        if port == 465:
            with smtplib.SMTP_SSL(host, port, context=context, timeout=12) as server:
                server.login(user, password)
                recipients = [to_email] + (cc or [])
                server.sendmail(user, recipients, msg.as_string())
        else:
            with smtplib.SMTP(host, port, timeout=12) as server:
                server.ehlo()
                server.starttls(context=context)
                server.login(user, password)
                recipients = [to_email] + (cc or [])
                server.sendmail(user, recipients, msg.as_string())

        viewer_url = "https://ethereal.email/messages" if "ethereal" in host.lower() else ""

        return {
            "success": True,
            "transport": "smtp",
            "message_id": msg.get("Message-ID", f"msg-{int(datetime.now().timestamp())}"),
            "sent_to": to_email,
            "subject": subject,
            "sender": f"{from_name or cfg['from_name']} <{user}>",
            "host": host,
            "sent_at": datetime.now().isoformat(),
            "viewer_url": viewer_url,
            "status": "LIVE_DELIVERED"
        }

    except smtplib.SMTPAuthenticationError:
        return {
            "success": False,
            "error": "SMTP Authentication failed. Check SMTP_USER and SMTP_PASSWORD. For Gmail, use an App Password.",
            "sent_at": datetime.now().isoformat()
        }
    except smtplib.SMTPException as e:
        return {"success": False, "error": f"SMTP transport error: {str(e)}", "sent_at": datetime.now().isoformat()}
    except Exception as e:
        return {"success": False, "error": f"Send failed: {str(e)}", "sent_at": datetime.now().isoformat()}


def send_cold_email(lead: Dict, email_data: Dict, sender_name: str = "Vinay Bhardwaj") -> Dict:
    """
    Convenience wrapper for sending a cold outreach email.
    """
    to_email = lead.get("email", "")
    if not to_email:
        return {"success": False, "error": "No email address for lead"}

    subject = email_data.get("subject_line_a", f"Quick question about {lead.get('company', 'your company')}")
    html_body = email_data.get("email_body", "")
    plain_text = email_data.get("plain_text_version", "")

    # Ensure HTML body
    if html_body and "<html" not in html_body.lower():
        html_body = f"<p>{html_body.replace(chr(10), '</p><p>')}</p>"

    cfg = get_smtp_config()
    return send_email(
        to_email=to_email,
        subject=subject,
        html_body=html_body,
        plain_text=plain_text,
        from_name=f"{sender_name} | SalesFlow AI",
        reply_to=cfg["sendgrid_from"] if cfg["sendgrid_enabled"] else cfg["user"]
    )


def send_and_log_cold_email(
    lead: Dict,
    email_data: Dict,
    sender_name: str = "Vinay Bhardwaj",
    lead_id: Optional[str] = None,
) -> Dict:
    """Send cold outreach email and persist tracking record to CRM database."""
    send_res = send_cold_email(lead, email_data, sender_name=sender_name)
    resolved_id = lead_id or lead.get("lead_id")
    if resolved_id:
        try:
            from tools.crm_database import save_email, mark_email_sent, log_activity
            eid = save_email(resolved_id, "cold", email_data)
            if send_res.get("success") and not send_res.get("simulated"):
                mark_email_sent(eid)
            log_activity(
                resolved_id,
                "email_dispatched",
                f"Cold email to {lead.get('email')}: {send_res.get('status')}",
                "sent" if send_res.get("success") else "failed",
                sender_name,
            )
        except Exception:
            pass
    return send_res


def send_admin_alert_email(lead: Dict, verification: Dict, qualification: Dict) -> Dict:
    """Send real internal notification email to ADMIN_EMAIL when a verified lead enters the pipeline."""
    cfg = get_smtp_config()
    admin_to = cfg.get("admin_email", "").strip()
    if not admin_to:
        return {"success": False, "skipped": True, "reason": "ADMIN_EMAIL not configured"}

    company = html.escape(str(lead.get("company") or "Unknown Company"))
    name = html.escape(str(lead.get("full_name") or "Unknown Contact"))
    email_addr = html.escape(str(lead.get("email") or ""))
    phone_val = html.escape(str(verification.get("phone") or lead.get("phone") or "Not provided"))
    v_score = verification.get("verification_score", 0)
    bant_score = qualification.get("composite_score", 0)
    temp = html.escape(str(qualification.get("lead_temperature", "Cold")))

    subject = f"[SalesFlow AI] New Verified {temp} Lead: {lead.get('company')} (BANT {bant_score}/100)"
    body_html = f"""
    <h2>New Verified Lead Processed</h2>
    <p><strong>Contact:</strong> {name} ({email_addr})<br>
    <strong>Phone:</strong> {phone_val}<br>
    <strong>Company:</strong> {company}<br>
    <strong>Verification:</strong> {verification.get('verified_status')} ({v_score}/100)<br>
    <strong>BANT Score:</strong> {bant_score}/100 ({temp})<br>
    <strong>Estimated Deal:</strong> {html.escape(str(qualification.get('estimated_deal_size') or 'TBD'))}</p>
    """
    plain = (
        f"New Verified Lead: {lead.get('full_name')} <{lead.get('email')}>\n"
        f"Company: {lead.get('company')} | Phone: {verification.get('phone') or lead.get('phone') or 'N/A'}\n"
        f"Verification: {verification.get('verified_status')} ({v_score}/100)\n"
        f"BANT: {bant_score}/100 ({qualification.get('lead_temperature', 'Cold')})"
    )
    return send_email(to_email=admin_to, subject=subject, html_body=body_html, plain_text=plain, respect_opt_out=False)


def send_hitl_approval_email(manager_email: str, approval_item: Dict, app_base_url: str = "") -> Dict:
    """Send HITL approval notification email with token & direct portal instructions."""
    if not manager_email:
        return {"success": False, "skipped": True, "reason": "Manager email not provided"}
    token = html.escape(str(approval_item.get("approval_token") or ""))
    title = html.escape(str(approval_item.get("title") or "HITL Approval Request"))
    company = html.escape(str(approval_item.get("lead_company") or ""))
    deal = html.escape(str(approval_item.get("deal_amount") or ""))
    base_link = (app_base_url or os.getenv("PUBLIC_APP_URL") or "").rstrip("/")
    review_line = f"<p><a class='cta-button' href='{html.escape(base_link)}'>Open HITL Supervisory Center</a></p>" if base_link else ""
    body_html = f"""
    <h2>HITL Supervisory Sign-Off Required</h2>
    <p><strong>Asset:</strong> {title}<br>
    <strong>Account:</strong> {company} · <strong>Value:</strong> {deal}<br>
    <strong>Approval Token:</strong> <code>{token}</code></p>
    {review_line}
    """
    return send_email(
        to_email=manager_email,
        subject=f"[HITL Sign-off] {approval_item.get('title', 'Approval Required')} ({approval_item.get('approval_token')})",
        html_body=body_html,
        plain_text=f"HITL Approval Required: {approval_item.get('title')} | Token: {approval_item.get('approval_token')}",
    )


def simulate_email_send(lead: Dict, email_data: Dict, sender_name: str = "Vinay Bhardwaj") -> Dict:
    """
    Simulate email dispatch for safe testing and offline verification without contacting real mail servers.
    """
    to_email = lead.get("email", "synthetic-prospect@example.com")
    subject = email_data.get("subject_line_a", f"Quick question about {lead.get('company', 'your company')}")
    return {
        "success": True,
        "simulated": True,
        "message_id": f"sim-msg-{int(datetime.now().timestamp())}",
        "sent_to": to_email,
        "subject": subject,
        "sender": f"{sender_name} | SalesFlow CRM <simulated@salesflow-crm.com>",
        "sent_at": datetime.now().isoformat(),
        "status": "SIMULATED_DISPATCH_OK"
    }


def _validate_email(email: str) -> bool:
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


_SAFE_EMAIL_TAGS = [
    "a", "b", "blockquote", "br", "code", "div", "em", "h1", "h2", "h3", "h4",
    "hr", "i", "li", "ol", "p", "pre", "span", "strong", "table", "tbody",
    "td", "th", "thead", "tr", "u", "ul",
]
_SAFE_EMAIL_ATTRIBUTES = {
    "a": ["href", "title"],
    "*": ["class"],
}
_SAFE_EMAIL_PROTOCOLS = ["http", "https", "mailto"]


def _sanitize_email_html_body(body: str) -> str:
    """Sanitize email HTML body using strict bleach allowlist sanitization."""
    raw = str(body or "")
    # Drop raw <script>/<style>/<iframe>/<object>/<embed> element contents cleanly before allowlist filtering
    stripped_blocks = re.sub(
        r"<\s*(script|style|iframe|object|embed|svg)[^>]*>.*?<\s*/\s*\1\s*>",
        "",
        raw,
        flags=re.IGNORECASE | re.DOTALL,
    )
    return bleach.clean(
        stripped_blocks,
        tags=_SAFE_EMAIL_TAGS,
        attributes=_SAFE_EMAIL_ATTRIBUTES,
        protocols=_SAFE_EMAIL_PROTOCOLS,
        strip=True,
    )


def _get_unsubscribe_secret() -> str:
    """Resolve HMAC signing secret for public /unsubscribe links."""
    return (
        os.getenv("UNSUBSCRIBE_SECRET")
        or os.getenv("WEBHOOK_HMAC_SECRET")
        or os.getenv("API_AUTH_TOKEN")
        or ""
    ).strip()


def sign_unsubscribe_email(email: str) -> str:
    """Return an HMAC-SHA256 hex signature for an opt-out email address, or '' if unconfigured."""
    secret = _get_unsubscribe_secret()
    normalized = (email or "").strip().lower()
    if not secret or not normalized:
        return ""
    return hmac.new(secret.encode("utf-8"), normalized.encode("utf-8"), hashlib.sha256).hexdigest()


def verify_unsubscribe_signature(email: str, sig: str) -> bool:
    """Verify HMAC-SHA256 signature for /unsubscribe requests (fail-closed)."""
    normalized = (email or "").strip().lower()
    candidate = (sig or "").strip().lower()
    expected = sign_unsubscribe_email(normalized)
    if not expected or not candidate:
        return False
    return hmac.compare_digest(candidate, expected)


def _wrap_html_template(body: str, subject: str, recipient_email: str = "") -> str:
    """Wrap email body in a clean, professional HTML template with compliance footer."""
    from urllib.parse import quote_plus
    safe_subject = html.escape(str(subject), quote=True)
    safe_body = _sanitize_email_html_body(body)
    base_url = (os.getenv("PUBLIC_APP_URL") or "").rstrip("/")
    sig = sign_unsubscribe_email(recipient_email) if recipient_email else ""
    unsub_url = (
        f"{base_url}/unsubscribe?email={quote_plus(recipient_email)}&sig={quote_plus(sig)}"
        if base_url and recipient_email and sig
        else "#unsubscribe"
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{safe_subject}</title>
  <style>
    body {{ margin:0; padding:0; background:#f8fafc; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif; }}
    .wrapper {{ max-width:600px; margin:20px auto; background:#ffffff; border:1px solid #e2e8f0; border-radius:8px; overflow:hidden; }}
    .header {{ background:#111827; padding:18px 28px; }}
    .header-title {{ color:#ffffff; font-size:16px; font-weight:700; margin:0; }}
    .content {{ padding:28px; color:#1e293b; line-height:1.7; }}
    .content p {{ margin:0 0 16px; }}
    .footer {{ background:#f8fafc; padding:14px 28px; border-top:1px solid #e2e8f0; font-size:12px; color:#64748b; }}
    .cta-button {{ display:inline-block; background:#2563eb; color:#ffffff; padding:11px 24px; border-radius:6px; text-decoration:none; font-weight:600; margin:10px 0; }}
    a {{ color:#2563eb; }}
  </style>
</head>
<body>
  <div class="wrapper">
    <div class="header">
      <p class="header-title">Vinay Bhardwaj | SalesFlow AI</p>
    </div>
    <div class="content">
      {safe_body}
    </div>
    <div class="footer">
      <p>SalesFlow AI · IIT Jammu Summer School Capstone<br>
      You're receiving this outreach because your business profile matched our B2B workflow analysis.<br>
      <a href="{html.escape(unsub_url, quote=True)}">Unsubscribe</a></p>
    </div>
  </div>
</body>
</html>"""


def get_smtp_status() -> Dict:
    """Return current active email transport status (SendGrid / Brevo / Apps Script / SMTP / Sandbox — no secrets exposed)."""
    cfg = get_smtp_config()
    if cfg["sendgrid_enabled"]:
        from_masked = cfg["sendgrid_from"]
        return {
            "configured": True,
            "transport": "sendgrid",
            "host": "api.sendgrid.com",
            "port": 443,
            "user": from_masked,
            "from_name": cfg["from_name"],
            "admin_email": cfg["admin_email"],
            "status": f"SendGrid Live API active ({from_masked})",
        }
    if cfg["brevo_enabled"]:
        from_masked = cfg["brevo_from"]
        return {
            "configured": True,
            "transport": "brevo",
            "host": "api.brevo.com",
            "port": 443,
            "user": from_masked,
            "from_name": cfg["from_name"],
            "admin_email": cfg["admin_email"],
            "status": f"Brevo HTTPS API active ({from_masked})",
        }
    if cfg["apps_script_enabled"]:
        return {
            "configured": True,
            "transport": "apps_script",
            "host": "script.google.com",
            "port": 443,
            "user": cfg["user"] or "Gmail Relay",
            "from_name": cfg["from_name"],
            "admin_email": cfg["admin_email"],
            "status": "Gmail Apps Script HTTPS relay active",
        }
    user_masked = cfg["user"][:3] + "***" + cfg["user"].split("@")[-1] if cfg["user"] and "@" in cfg["user"] else ("Configured" if cfg["user"] else "Not set")
    viewer = " · Review online: https://ethereal.email/messages" if "ethereal" in cfg["host"].lower() else ""
    return {
        "configured": cfg["enabled"],
        "transport": cfg["transport"],
        "host": cfg["host"],
        "port": cfg["port"],
        "user": user_masked,
        "from_name": cfg["from_name"],
        "admin_email": cfg["admin_email"],
        "status": f"Ready to send real emails via {cfg['host']}:{cfg['port']}{viewer}" if cfg["enabled"] else "Sandbox mode active: set SENDGRID_API_KEY or SMTP credentials for live email delivery"
    }
