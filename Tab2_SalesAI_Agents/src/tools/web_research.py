"""
Web Research Tool
=================
Real web data enrichment for leads.
Uses public APIs (DuckDuckGo Instant Answer, Wikipedia, Hunter.io concepts)
and web scraping (requests + basic parsing) — no paid API keys needed.
"""

import re
import json
import time
import socket
import ipaddress
import requests
from typing import Optional, Dict, List
from urllib.parse import quote_plus, urlparse, urljoin


HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/html;q=0.9",
}

TIMEOUT = 8


def search_duckduckgo(query: str) -> List[Dict]:
    """Search using DuckDuckGo Instant Answer API (free, no key needed)."""
    try:
        url = f"https://api.duckduckgo.com/?q={quote_plus(query)}&format=json&no_html=1&skip_disambig=1"
        resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        data = resp.json()
        results = []

        # Abstract
        if data.get("Abstract"):
            results.append({
                "type": "abstract",
                "title": data.get("Heading", query),
                "text": data["Abstract"][:500],
                "source": data.get("AbstractURL", "")
            })

        # Related topics
        for topic in data.get("RelatedTopics", [])[:5]:
            if isinstance(topic, dict) and topic.get("Text"):
                results.append({
                    "type": "related",
                    "text": topic["Text"][:300],
                    "source": topic.get("FirstURL", "")
                })

        return results
    except Exception:
        return []


def search_wikipedia(query: str) -> Dict:
    """Search Wikipedia REST API for verified corporate intelligence (free, high fidelity)."""
    try:
        clean = query.strip()
        headers = {"User-Agent": "SalesFlowAI/1.0 (academic research; contact@salesflow.internal)"}
        # Direct summary lookup
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{quote_plus(clean.replace(' ', '_'))}"
        resp = requests.get(url, headers=headers, timeout=TIMEOUT)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("extract"):
                return {
                    "found": True,
                    "title": data.get("title", clean),
                    "summary": data.get("extract", "")[:600],
                    "url": data.get("content_urls", {}).get("desktop", {}).get("page", ""),
                    "description": data.get("description", "")
                }
        # Fallback search API
        s_url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={quote_plus(clean)}&format=json"
        s_resp = requests.get(s_url, headers=headers, timeout=TIMEOUT)
        if s_resp.status_code == 200:
            hits = s_resp.json().get("query", {}).get("search", [])
            if hits:
                top = hits[0]
                snippet = re.sub(r'<[^>]+>', '', top.get("snippet", ""))
                return {
                    "found": True,
                    "title": top.get("title"),
                    "summary": snippet[:500],
                    "url": f"https://en.wikipedia.org/wiki/{quote_plus(top.get('title', '').replace(' ', '_'))}",
                    "description": ""
                }
    except Exception:
        pass
    return {"found": False, "title": "", "summary": "", "url": "", "description": ""}


def get_company_info_duckduckgo(company_name: str) -> Dict:
    """Get company information from DuckDuckGo."""
    results = search_duckduckgo(f"{company_name} company startup B2B")
    if not results:
        results = search_duckduckgo(company_name)

    combined_text = " ".join([r.get("text", "") for r in results])
    return {
        "company": company_name,
        "raw_text": combined_text[:800],
        "sources": [r.get("source", "") for r in results if r.get("source")],
        "found": len(results) > 0
    }


def _validate_public_http_url(url: str) -> Optional[str]:
    """Validate URL uses http(s) and resolves only to global/public IP addresses (blocks SSRF)."""
    try:
        parsed = urlparse(url)
    except Exception:
        return "Invalid URL"
    if parsed.scheme not in ("http", "https"):
        return "Unsupported URL scheme"
    hostname = parsed.hostname
    if not hostname:
        return "Missing hostname"
    if hostname.lower() in ("localhost", "localhost.localdomain"):
        return "Blocked private or loopback host"
    try:
        addr_infos = socket.getaddrinfo(hostname, parsed.port or (443 if parsed.scheme == "https" else 80), type=socket.SOCK_STREAM)
    except socket.gaierror:
        return "DNS resolution failed"
    if not addr_infos:
        return "No resolved addresses"
    for info in addr_infos:
        ip_str = info[4][0].split("%")[0]
        try:
            ip_obj = ipaddress.ip_address(ip_str)
        except ValueError:
            return "Invalid resolved IP address"
        if (
            ip_obj.is_private
            or ip_obj.is_loopback
            or ip_obj.is_link_local
            or ip_obj.is_multicast
            or ip_obj.is_reserved
            or ip_obj.is_unspecified
            or not ip_obj.is_global
        ):
            return f"Blocked non-public IP address ({ip_obj})"
    return None


def check_website_live(url: str) -> Dict:
    """Check if a company website is live and get basic meta info."""
    if not url:
        return {"live": False, "url": url}
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    current_url = url
    try:
        resp = None
        for _ in range(4):
            err = _validate_public_http_url(current_url)
            if err:
                return {"live": False, "url": current_url, "error": err}
            resp = requests.get(current_url, headers=HEADERS, timeout=TIMEOUT, allow_redirects=False, verify=True)
            if resp.is_redirect or resp.is_permanent_redirect:
                location = resp.headers.get("Location")
                if not location:
                    break
                current_url = urljoin(current_url, location)
                continue
            break

        html = resp.text[:5000] if resp is not None else ""

        # Extract title
        title_match = re.search(r'<title[^>]*>(.*?)</title>', html, re.IGNORECASE | re.DOTALL)
        title = title_match.group(1).strip() if title_match else ""

        # Extract description
        desc_match = re.search(r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']+)', html, re.IGNORECASE)
        description = desc_match.group(1).strip() if desc_match else ""

        # Extract keywords
        kw_match = re.search(r'<meta[^>]*name=["\']keywords["\'][^>]*content=["\']([^"\']+)', html, re.IGNORECASE)
        keywords = kw_match.group(1).strip() if kw_match else ""

        # Detect tech signals
        tech_signals = []
        tech_patterns = {
            "React": ["react", "_next", "NextJS"],
            "WordPress": ["wp-content", "wordpress"],
            "Shopify": ["shopify", "myshopify"],
            "HubSpot": ["hubspot", "hs-scripts"],
            "Salesforce": ["salesforce", "pardot"],
            "Intercom": ["intercom"],
            "Zendesk": ["zendesk"],
            "Stripe": ["stripe"],
            "Google Analytics": ["gtag", "google-analytics", "UA-"],
            "Hotjar": ["hotjar"],
            "Drift": ["drift"],
        }
        for tech, patterns in tech_patterns.items():
            if any(p.lower() in html.lower() for p in patterns):
                tech_signals.append(tech)

        return {
            "live": True,
            "url": current_url,
            "title": title[:100],
            "description": description[:300],
            "keywords": keywords[:200],
            "tech_signals": tech_signals,
            "status_code": resp.status_code if resp is not None else 0
        }
    except requests.exceptions.SSLError:
        return {"live": False, "url": current_url, "error": "SSL certificate verification failed"}
    except Exception as e:
        return {"live": False, "url": current_url, "error": str(e)[:100]}


def get_linkedin_signals(company_name: str, person_name: str = "") -> Dict:
    """
    Get LinkedIn signals via DuckDuckGo (LinkedIn blocks direct scraping).
    Searches for LinkedIn profile/company data via search engine results.
    """
    results = {}

    # Search for company on LinkedIn via DDG
    company_query = f"site:linkedin.com/company {company_name}"
    co_results = search_duckduckgo(company_query)
    if co_results:
        results["company_linkedin"] = co_results[0].get("text", "")

    # Search for person on LinkedIn via DDG
    if person_name:
        person_query = f"site:linkedin.com/in {person_name} {company_name}"
        p_results = search_duckduckgo(person_query)
        if p_results:
            results["person_linkedin"] = p_results[0].get("text", "")

    return results


def get_news_signals(company_name: str) -> List[Dict]:
    """Get recent news and industry signals via HackerNews Algolia API + DDG."""
    news = []
    try:
        hn_url = f"https://hn.algolia.com/api/v1/search?query={quote_plus(company_name)}&tags=story&hitsPerPage=5"
        resp = requests.get(hn_url, headers=HEADERS, timeout=TIMEOUT)
        if resp.status_code == 200:
            hits = resp.json().get("hits", [])
            for h in hits:
                title = h.get("title")
                url = h.get("url") or f"https://news.ycombinator.com/item?id={h.get('objectID')}"
                if title:
                    news.append({
                        "headline": title[:150],
                        "source": url,
                        "relevance": "high" if any(w in title.lower() for w in ["fund", "launch", "partner", "hire", "expand", "scale", "raise"]) else "medium"
                    })
    except Exception:
        pass

    if not news:
        try:
            query = f"{company_name} funding OR launch OR partnership OR growth OR hiring 2025 OR 2026"
            results = search_duckduckgo(query)
            for r in results[:5]:
                if r.get("text"):
                    news.append({
                        "headline": r["text"][:150],
                        "source": r.get("source", ""),
                        "relevance": "high" if any(w in r["text"].lower() for w in ["fund", "launch", "partner", "hire", "expand"]) else "medium"
                    })
        except Exception:
            pass

    return news


def enrich_lead(
    company_name: str,
    contact_name: str = "",
    website: str = "",
    industry: str = "",
    precomputed_website_data: Optional[Dict] = None,
) -> Dict:
    """
    Master enrichment function — aggregates all data sources concurrently.
    Returns a rich profile with real data from the web.
    """
    from concurrent.futures import ThreadPoolExecutor

    enrichment = {
        "company": company_name,
        "contact": contact_name,
        "enriched_at": __import__('datetime').datetime.now().isoformat(),
        "data_sources": []
    }

    with ThreadPoolExecutor(max_workers=5) as pool:
        fut_site = None if (precomputed_website_data is not None or not website) else pool.submit(check_website_live, website)
        fut_wiki = pool.submit(search_wikipedia, company_name)
        fut_ddg = pool.submit(get_company_info_duckduckgo, company_name)
        fut_news = pool.submit(get_news_signals, company_name)
        fut_li = pool.submit(get_linkedin_signals, company_name, contact_name)

        site_data = precomputed_website_data if precomputed_website_data is not None else (fut_site.result() if fut_site else None)
        if site_data:
            enrichment["website_data"] = site_data
            if site_data.get("live"):
                enrichment["data_sources"].append("website")
                enrichment["tech_stack_detected"] = site_data.get("tech_signals", [])

        wiki = fut_wiki.result()
        co_info = fut_ddg.result()
        if wiki.get("found"):
            enrichment["wikipedia_summary"] = wiki
            enrichment["data_sources"].append("wikipedia")
            if not co_info.get("found"):
                co_info = {
                    "company": company_name,
                    "raw_text": f"{wiki['title']}: {wiki['summary']}",
                    "sources": [wiki["url"]],
                    "found": True
                }
            else:
                co_info["raw_text"] = f"{wiki['summary']} | " + co_info["raw_text"]
                co_info["sources"].append(wiki["url"])

        enrichment["company_web_info"] = co_info
        if co_info.get("found") and "web_search" not in enrichment["data_sources"]:
            enrichment["data_sources"].append("web_search")

        news = fut_news.result()
        enrichment["recent_news"] = news
        if news:
            enrichment["data_sources"].append("news")

        li_signals = fut_li.result()
        enrichment["linkedin_signals"] = li_signals
        if li_signals:
            enrichment["data_sources"].append("linkedin_search")

    # Infer from all data
    enrichment["summary"] = _build_enrichment_summary(enrichment, industry)

    return enrichment


def _build_enrichment_summary(enrichment: Dict, industry: str = "") -> Dict:
    """Build a summary of key insights from enrichment data."""
    tech_stack = enrichment.get("tech_stack_detected", [])
    news = enrichment.get("recent_news", [])
    website_data = enrichment.get("website_data", {})
    web_text = enrichment.get("company_web_info", {}).get("raw_text", "")

    # Infer company size from signals
    size_signals = []
    if any(w in web_text.lower() for w in ["series a", "series b", "seed"]):
        size_signals.append("startup/early-stage")
    if any(w in web_text.lower() for w in ["enterprise", "fortune 500", "global"]):
        size_signals.append("enterprise")
    if any(w in web_text.lower() for w in ["50 employees", "100 employees", "team of"]):
        size_signals.append("smb")

    # Revenue triggers
    triggers = []
    for n in news:
        h = n.get("headline", "").lower()
        if "fund" in h or "raise" in h or "million" in h:
            triggers.append(f"Funding activity: {n['headline'][:80]}")
        if "hire" in h or "hiring" in h or "expand" in h:
            triggers.append(f"Growth signal: {n['headline'][:80]}")
        if "partner" in h or "launch" in h:
            triggers.append(f"Business event: {n['headline'][:80]}")

    # Tech stack insights
    crm_tools = [t for t in tech_stack if t in ["HubSpot", "Salesforce", "Zendesk", "Intercom", "Drift"]]
    analytics_tools = [t for t in tech_stack if t in ["Google Analytics", "Hotjar"]]

    return {
        "size_signals": size_signals[:2] if size_signals else ["unknown"],
        "business_triggers": triggers[:3],
        "current_crm_tools": crm_tools,
        "analytics_tools": analytics_tools,
        "website_live": website_data.get("live", False),
        "website_description": website_data.get("description", ""),
        "data_quality": "high" if len(enrichment.get("data_sources", [])) >= 3 else "medium" if len(enrichment.get("data_sources", [])) >= 2 else "low"
    }


_DISPOSABLE_OR_TEST_DOMAINS = {
    "example.com", "example.org", "example.net", "example.test",
    "test.com", "invalid", "localhost", "mailinator.com",
    "guerrillamail.com", "tempmail.com", "10minutemail.com", "yopmail.com",
}
_FREE_WEBMAIL_DOMAINS = {
    "gmail.com", "googlemail.com", "yahoo.com", "outlook.com",
    "hotmail.com", "live.com", "icloud.com", "me.com",
    "proton.me", "protonmail.com", "aol.com",
}


def _lookup_mx_doh(domain: str) -> List[str]:
    """Query DNS-over-HTTPS (Google DNS) for MX records without extra pip packages."""
    try:
        resp = requests.get(
            f"https://dns.google/resolve?name={quote_plus(domain)}&type=MX",
            headers={"Accept": "application/dns-json"},
            timeout=4,
        )
        if resp.status_code != 200:
            return []
        data = resp.json()
        if data.get("Status") != 0:
            return []
        hosts = []
        for ans in data.get("Answer", []) or []:
            if ans.get("type") == 15 and ans.get("data"):
                parts = str(ans["data"]).split(None, 1)
                hosts.append((parts[1] if len(parts) == 2 else parts[0]).rstrip("."))
        return hosts[:5]
    except Exception:
        return []


def verify_email_and_domain(email: str, website: str = "") -> Dict:
    """Verify email syntax, disposable/freemail status, live DNS + MX records, and company website."""
    clean_email = (email or "").strip()
    syntax_valid = bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", clean_email))
    domain = clean_email.rsplit("@", 1)[-1].lower() if "@" in clean_email else ""
    warnings: List[str] = []

    is_disposable_or_test = (
        not domain
        or domain in _DISPOSABLE_OR_TEST_DOMAINS
        or domain.endswith((".test", ".invalid", ".local", ".localhost"))
    )
    if not syntax_valid:
        warnings.append("Invalid email syntax.")
    if is_disposable_or_test and domain:
        warnings.append(f"Domain '{domain}' is a placeholder or disposable domain.")

    is_freemail = domain in _FREE_WEBMAIL_DOMAINS
    if is_freemail:
        warnings.append(f"Email uses free webmail ({domain}) instead of a corporate domain.")

    dns_a_valid = False
    mx_hosts: List[str] = []
    if syntax_valid and domain and not is_disposable_or_test:
        try:
            socket.getaddrinfo(domain, None)
            dns_a_valid = True
        except Exception:
            dns_a_valid = False
        mx_hosts = _lookup_mx_doh(domain)
        if not mx_hosts and not dns_a_valid:
            warnings.append(f"Domain '{domain}' failed DNS & MX lookup (domain may not exist).")
        elif not mx_hosts:
            warnings.append(f"No MX mail server records found for '{domain}'.")

    # Determine website to verify
    target_website = (website or "").strip()
    if not target_website and domain and not is_freemail and not is_disposable_or_test:
        target_website = f"https://{domain}"

    website_data = check_website_live(target_website) if target_website else {"live": False, "url": ""}
    if target_website and not website_data.get("live"):
        warnings.append(f"Website check failed for '{target_website}': {website_data.get('error', 'unreachable')}.")

    return {
        "email": clean_email,
        "email_syntax_valid": syntax_valid,
        "domain": domain,
        "is_disposable_or_test": is_disposable_or_test,
        "is_freemail": is_freemail,
        "dns_a_valid": dns_a_valid,
        "mx_records_found": len(mx_hosts) > 0,
        "mx_hosts": mx_hosts,
        "website_checked": target_website,
        "website_data": website_data,
        "warnings": warnings,
    }


def verify_real_lead(
    full_name: str,
    company: str,
    email: str,
    website: str = "",
    industry: str = "",
) -> Dict:
    """Perform real live lead verification (DNS/MX + website + Wikipedia + DuckDuckGo + News)."""
    email_check = verify_email_and_domain(email, website=website)
    resolved_site = email_check.get("website_checked") or website or ""
    enrichment = enrich_lead(
        company_name=(company or "").strip(),
        contact_name=(full_name or "").strip(),
        website=resolved_site,
        industry=(industry or "").strip(),
        precomputed_website_data=email_check.get("website_data"),
    )

    website_live = bool(email_check.get("website_data", {}).get("live"))
    mx_ok = bool(email_check.get("mx_records_found"))
    dns_ok = bool(email_check.get("dns_a_valid"))
    wiki_found = bool(enrichment.get("wikipedia_summary", {}).get("found"))
    ddg_found = bool(enrichment.get("company_web_info", {}).get("found"))
    news_count = len(enrichment.get("recent_news", []) or [])
    is_bad_domain = bool(email_check.get("is_disposable_or_test"))

    score = 0
    if email_check["email_syntax_valid"] and not is_bad_domain:
        score += 15
    if mx_ok:
        score += 25
    elif dns_ok:
        score += 10
    if website_live:
        score += 25
    if wiki_found:
        score += 15
    elif ddg_found:
        score += 10
    if news_count > 0:
        score += 10
    if not email_check["is_freemail"] and not is_bad_domain and mx_ok:
        score += 10

    if not email_check["email_syntax_valid"] or is_bad_domain or (not mx_ok and not dns_ok):
        verified_status = "UNVERIFIED_OR_FAKE"
    elif email_check["is_freemail"]:
        verified_status = "VERIFIED_FREEMAIL"
    else:
        verified_status = "VERIFIED_CORPORATE"

    return {
        "verified_status": verified_status,
        "is_real_lead": verified_status in ("VERIFIED_CORPORATE", "VERIFIED_FREEMAIL"),
        "verification_score": min(100, score),
        "email_syntax_valid": email_check["email_syntax_valid"],
        "domain": email_check["domain"],
        "is_disposable_or_test": is_bad_domain,
        "is_freemail": email_check["is_freemail"],
        "dns_a_valid": dns_ok,
        "mx_records_found": mx_ok,
        "mx_hosts": email_check["mx_hosts"],
        "website_checked": resolved_site,
        "website_live": website_live,
        "website_title": email_check.get("website_data", {}).get("title", ""),
        "tech_stack_detected": enrichment.get("tech_stack_detected", []),
        "wikipedia_found": wiki_found,
        "wikipedia_url": enrichment.get("wikipedia_summary", {}).get("url", ""),
        "news_count": news_count,
        "data_sources": enrichment.get("data_sources", []),
        "warnings": email_check["warnings"],
        "enrichment": enrichment,
    }
