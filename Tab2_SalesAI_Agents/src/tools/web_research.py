"""
Web Research Tool
=================
Real web data enrichment for leads.
Uses public APIs (DuckDuckGo Instant Answer, Wikipedia, Hunter.io concepts)
and web scraping (requests + basic parsing) — no paid API keys needed.
"""

import os
import re
import json
import time
import socket
import ipaddress
import requests
from typing import Optional, Dict, List, Any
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
        candidates = [ip_obj]
        if getattr(ip_obj, "ipv4_mapped", None):
            candidates.append(ip_obj.ipv4_mapped)
        for addr in candidates:
            if (
                addr.is_private
                or addr.is_loopback
                or addr.is_link_local
                or getattr(addr, "is_site_local", False)
                or addr.is_multicast
                or addr.is_reserved
                or addr.is_unspecified
                or not addr.is_global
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
    # RFC / Test / Local placeholders
    "example.com", "example.org", "example.net", "example.test",
    "test.com", "test.org", "test.net", "invalid", "localhost",
    "fake.com", "fakeemail.com", "fakeemail.xyz", "nowhere.com", "dummy.com",
    "placeholder.com", "sample.com", "notreal.com", "noemail.com", "none.com",
    # Major temporary / burner / disposable email providers (200+ list)
    "mailinator.com", "mailinator.net", "mailinator.org", "mailinator2.com",
    "guerrillamail.com", "guerrillamail.net", "guerrillamail.org", "guerrillamail.biz",
    "guerrillamail.de", "guerrillamailblock.com", "sharklasers.com", "grr.la",
    "pokemail.net", "spam4.me", "tempmail.com", "temp-mail.org", "temp-mail.io",
    "temp-mail.de", "tempmailo.com", "tempmailaddress.com", "tempmailer.com",
    "10minutemail.com", "10minutemail.net", "10minutemail.org", "10minmail.com",
    "20minutemail.com", "yopmail.com", "yopmail.fr", "yopmail.net", "cool.fr.nf",
    "jetable.fr.nf", "nospam.ze.tc", "nomail.xl.cx", "mega.zik.dj", "speed.1s.fr",
    "courriel.fr.nf", "moncourrier.fr.nf", "monemail.fr.nf", "monmail.fr.nf",
    "throwawaymail.com", "throwaway.email", "trashmail.com", "trashmail.net",
    "trashmail.org", "trashmail.de", "trash-mail.com", "trashemail.de",
    "getnada.com", "nada.email", "dispostable.com", "mintemail.com",
    "fakeinbox.com", "maildrop.cc", "mailnesia.com", "mailcatch.com",
    "mytemp.email", "mohmal.com", "emailondeck.com", "burnermail.io",
    "harakirimail.com", "spamgourmet.com", "spamex.com", "spamfree24.org",
    "spamhole.com", "spambox.us", "spamavert.com", "spamcon.org", "spamcowboy.com",
    "discard.email", "discardmail.com", "discardmail.de", "spambog.com",
    "spambog.de", "spambog.ru", "inboxkitten.com", "moakt.com", "moakt.ws",
    "anonbox.net", "anonymbox.com", "antispam.de", "binkmail.com", "bobmail.info",
    "bofthew.com", "brefmail.com", "bsnow.net", "bugmenot.com", "bumpymail.com",
    "chogmail.com", "clrmail.com", "cmail.net", "cmail.org", "consumerriot.com",
    "coolandwacky.us", "crapmail.org", "crazymailing.com", "cubiclink.com",
    "curryworld.de", "cust.in", "dacoolest.com", "dandikmail.com", "dayrep.com",
    "deadaddress.com", "deadspam.com", "despam.it", "despammed.com", "devnullmail.com",
    "dfgh.net", "digitalsanctuary.com", "dodgit.com", "dodgit.org", "donemail.ru",
    "dontreg.com", "dontsendmespam.de", "drdrb.net", "dump-email.info", "dumpandjunk.com",
    "dumpmail.de", "dumpyemail.com", "e4ward.com", "easytrashmail.com", "einrot.com",
    "email60.com", "emaildienst.de", "emailgo.de", "emailias.com", "emailinfive.com",
    "emailmiser.com", "emailsensei.com", "emailtemporario.com.br", "emailto.de",
    "emailwarden.com", "emailx.at.hm", "emailxfer.com", "emz.net", "enterto.com",
    "ephemail.net", "etranquil.com", "etranquil.net", "etranquil.org", "explodemail.com",
    "fastacura.com", "fastchevy.com", "fastchrysler.com", "fastkawasaki.com",
    "fastmazda.com", "fastmitsubishi.com", "fastnissan.com", "fastsubaru.com",
    "fastsuzuki.com", "fasttoyota.com", "fastyamaha.com", "filzmail.com",
    "fixmail.tk", "fizmail.com", "fleckens.hu", "fr33mail.info", "frapmail.com",
    "front14.org", "fux0ringduh.com", "garliclife.com", "get1mail.com",
    "get2mail.fr", "getairmail.com", "getonemail.com", "getonemail.net",
    "ghosttexter.de", "girlsundertheinfluence.com", "gishpuppy.com", "goemailgo.com",
    "gotmail.com", "gotmail.net", "gotmail.org", "gotti.otherinbox.com",
    "great-host.in", "greensloth.com", "gsrv.co.uk", "h8s.org", "haltospam.com",
    "hatespam.org", "herp.in", "hidemail.de", "hidzz.com", "hmamail.com",
    "hochsitze.com", "hotpop.com", "hulapla.de", "ieatspam.eu", "ieatspam.info",
    "ihateyoualot.info", "iheartspam.org", "imails.info", "inbax.tk", "inbox.si",
    "inboxalias.com", "inboxclean.com", "inboxclean.org", "incognitomail.com",
    "incognitomail.net", "incognitomail.org", "insorg-mail.info", "instant-mail.de",
    "ipoo.org", "irish2me.com", "iwi.net", "jetable.com", "jetable.net",
    "jetable.org", "jnxjn.com", "junk1e.com", "kasmail.com", "kaspop.com",
    "keepmymail.com", "killmail.com", "killmail.net", "kir.ch.tc", "klassmaster.com",
    "klassmaster.net", "klzlk.com", "kulturbetrieb.info", "kurzepost.de",
    "lifebyfood.com", "link2mail.net", "litedrop.com", "lol.ovpn.to", "lookugly.com",
    "lopl.co.cc", "lortemail.dk", "lr78.com", "maboard.com", "mail-filter.com",
    "mail-temporaire.fr", "mail.by", "mail.mezimages.net", "mail2rss.org",
    "mail333.com", "mail4trash.com", "mailbidon.com", "mailblocks.com",
    "mailde.de", "mailde.info", "maildx.com", "maileater.com", "mailexpire.com",
    "mailfa.tk", "mailforspam.com", "mailfreeonline.com", "mailin8r.com",
    "mailinater.com", "mailincubator.com", "mailismagic.com", "mailme.ir",
    "mailme.lv", "mailmetrash.com", "mailmoat.com", "mailnator.com", "mailnull.com",
    "mailorg.org", "mailpick.biz", "mailrock.biz", "mailscrap.com", "mailshell.com",
    "mailsiphon.com", "mailslite.com", "mailtemp.info", "mailtothis.com",
    "mailzilla.com", "mailzilla.org", "makemetheking.com", "manybrain.com",
    "mbx.cc", "mega.zik.dj", "meinspamschutz.de", "meltmail.com", "messagebeamer.de",
    "mierdamail.com", "migumail.com", "moburl.com", "moncourrier.fr.nf",
    "mt2009.com", "mx0.wwwnew.eu", "mycleaninbox.net", "mypartyclip.de",
    "myphantomemail.com", "myspaceinc.com", "myspaceinc.net", "myspaceinc.org",
    "myspacepimpedup.com", "myspamless.com", "mytrashmail.com", "neomailbox.com",
    "nepwk.com", "nervmich.net", "nervtmich.net", "netmails.com", "netmails.net",
    "netzidiot.de", "neverbox.com", "nice-4u.com", "nincsmail.com", "nnh.com",
    "no-spam.ws", "nobulk.com", "noclickemail.com", "nogmailspam.info",
    "nomail.pw", "nomail2me.com", "nomorespamemails.com", "nospam4.us",
    "nospamfor.us", "nospamthanks.info", "notmailinator.com", "nowmymail.com",
    "nurfuerspam.de", "nus.edu.sg", "nwldx.com", "objectmail.com", "obobbo.com",
    "oneoffemail.com", "onewaymail.com", "online.ms", "oopi.org", "ordinaryamerican.net",
    "otherinbox.com", "ourklips.com", "outlawspam.com", "ovpn.to", "owlpic.com",
    "pancakemail.com", "pimpedupmyspace.com", "pjjkp.com", "plexolan.de",
    "politikerclub.de", "poofy.org", "pookmail.com", "privacy.net", "proxymail.eu",
    "prtnx.com", "punkass.com", "putthisinyourspamdatabase.com", "qq.com",
    "quickinbox.com", "rcpt.at", "recode.me", "recursor.net", "regbypass.com",
    "regbypass.comsafe-mail.net", "rejectmail.com", "rklips.com", "rmqkr.net",
    "rppkn.com", "rtrtr.com", "s0ny.net", "safe-mail.net", "safersignup.de",
    "safetymail.info", "safetypost.de", "sandelf.de", "saynotospams.com",
    "selfdestructingmail.com", "sendspamhere.com", "shiftmail.com", "shitmail.me",
    "shortmail.net", "sibmail.com", "skeefmail.com", "slaskpost.se", "slopsbox.com",
    "smellfear.com", "snakemail.com", "sneakemail.com", "snkmail.com", "sofimail.com",
    "sofort-mail.de", "sogetthis.com", "soodonims.com", "spam.la", "spam.su",
    "spamail.de", "spambob.com", "spambob.net", "spambob.org", "spambog.com",
    "spambooger.com", "spamcannon.com", "spamcannon.net", "spamcero.com",
    "spamcon.org", "spamcorptastic.com", "spamday.com", "spamex.com", "spamfree24.com",
    "spamfree24.de", "spamfree24.eu", "spamfree24.info", "spamfree24.net",
    "spamgourmet.net", "spamgourmet.org", "spamherelots.com", "spamhereplease.com",
    "spamify.com", "spaminator.de", "spamkill.info", "spaml.com", "spaml.de",
    "spammotel.com", "spamobox.com", "spamoff.de", "spamslicer.com", "spamspot.com",
    "spamthis.co.uk", "spamthisplease.com", "spamtrail.com", "speed.1s.fr",
    "supergreatmail.com", "supermailer.jp", "suremail.info", "teewars.org",
    "teleworm.com", "teleworm.us", "tempalias.com", "tempe-mail.com",
    "tempemail.biz", "tempemail.com", "tempemail.net", "tempinbox.co.uk",
    "tempinbox.com", "tempmail.eu", "tempmail.it", "tempmail2.com",
    "tempmaildemo.com", "tempmailer.de", "tempomail.fr", "temporarily.de",
    "temporarioemail.com.br", "temporaryemail.net", "temporaryforwarding.com",
    "temporaryinbox.com", "thankyou2010.com", "thisisnotmyrealemail.com",
    "throwawayemailaddress.com", "tilien.com", "tmailinator.com", "tradermail.info",
    "trash-amil.com", "trash-mail.at", "trash-mail.de", "trash2009.com",
    "trashemail.de", "trashmail.at", "trashmail.me", "trashymail.com",
    "trillianpro.com", "turual.com", "twinmail.de", "tyldd.com", "uggsrock.com",
    "upliftnow.com", "uplipht.com", "venompen.com", "veryrealemail.com",
    "vidchart.com", "viditag.com", "viewcastmedia.com", "viewcastmedia.net",
    "viewcastmedia.org", "webm4il.info", "wegwerfadresse.de", "wegwerfemail.de",
    "wegwerfmail.de", "wegwerfmail.net", "wegwerfmail.org", "wetrainbayarea.com",
    "wetrainbayarea.org", "wh4f.org", "whyspam.me", "willselfdestruct.com",
    "winemaven.info", "wronghead.com", "wuzup.net", "wuzupmail.net", "www.e4ward.com",
    "www.mailinator.com", "wwwnew.eu", "xagloo.com", "xemaps.com", "xents.com",
    "xmaily.com", "xoxy.net", "yep.it", "yogamaven.com", "yuurok.com",
    "zehnminutenmail.de", "zippymail.info", "zoaxe.com", "zoemail.org",
    "guerrillamail.info", "mail-temp.com", "tmpmail.org", "tmpmail.net",
    "mohmal.im", "emailfake.com", "generator.email", "fakemail.net",
}
_FREE_WEBMAIL_DOMAINS = {
    "gmail.com", "googlemail.com", "yahoo.com", "yahoo.co.in", "yahoo.co.uk",
    "outlook.com", "hotmail.com", "live.com", "msn.com", "icloud.com", "me.com",
    "mac.com", "proton.me", "protonmail.com", "pm.me", "aol.com", "zoho.com",
    "gmx.com", "gmx.net", "yandex.com", "yandex.ru", "rediffmail.com",
}


def verify_email_abstract_api(email: str) -> Dict[str, Any]:
    """Verify email deliverability & disposable score via Abstract API (Email Intelligence v1 or legacy Email Validation)."""
    api_key = (os.getenv("ABSTRACT_EMAIL_API_KEY") or os.getenv("ABSTRACT_API_KEY") or "").strip()
    if not api_key:
        return {"configured": False, "deliverability": "NOT_CONFIGURED"}
    try:
        resp = None
        for endpoint in (
            "https://emailreputation.abstractapi.com/v1/",
            "https://emailvalidation.abstractapi.com/v1/",
        ):
            resp = requests.get(endpoint, params={"api_key": api_key, "email": email}, timeout=5)
            if resp.status_code == 200 or resp.status_code not in (401, 403, 404):
                break
        if resp is None or resp.status_code != 200:
            return {
                "configured": True,
                "deliverability": "API_ERROR",
                "status_code": resp.status_code if resp is not None else 0,
            }
        data = resp.json()
        # New Email Intelligence v1 schema vs legacy Email Validation v1 schema
        if "email_deliverability" in data:
            deliv = data.get("email_deliverability") or {}
            qual = data.get("email_quality") or {}
            return {
                "configured": True,
                "deliverability": str(deliv.get("status") or "UNKNOWN").upper(),
                "is_valid_format": bool(deliv.get("is_format_valid", True)),
                "is_disposable_email": bool(qual.get("is_disposable", False)),
                "is_mx_found": bool(deliv.get("is_mx_valid", False)),
                "is_smtp_valid": bool(deliv.get("is_smtp_valid", False)),
                "quality_score": qual.get("score"),
            }
        return {
            "configured": True,
            "deliverability": str(data.get("deliverability") or "UNKNOWN").upper(),
            "is_valid_format": bool((data.get("is_valid_format") or {}).get("value", True)),
            "is_disposable_email": bool((data.get("is_disposable_email") or {}).get("value", False)),
            "is_mx_found": bool((data.get("is_mx_found") or {}).get("value", False)),
            "is_smtp_valid": bool((data.get("is_smtp_valid") or {}).get("value", False)),
            "quality_score": data.get("quality_score"),
        }
    except Exception as exc:
        return {"configured": True, "deliverability": "API_UNREACHABLE", "error": str(exc)[:120]}


def verify_phone_number(phone: str = "") -> Dict[str, Any]:
    """Validate phone number syntax, detect fake/test sequences, and query Abstract Phone API if configured."""
    raw = (phone or "").strip()
    if not raw:
        return {
            "provided": False,
            "valid": None,
            "e164": "",
            "country": "",
            "carrier": "",
            "method": "not_provided",
            "warning": "",
        }

    digits = re.sub(r"\D", "", raw)
    # Reject obvious fake/synthetic sequences immediately
    is_fake_pattern = (
        len(digits) < 7
        or len(digits) > 15
        or len(set(digits)) <= 2
        or digits in ("1234567890", "0123456789", "9876543210", "123456789", "1234567")
        or bool(re.search(r"(?:^|\D)555[-.\s]?01\d{2}$", raw))
    )
    if is_fake_pattern:
        return {
            "provided": True,
            "valid": False,
            "e164": "",
            "country": "",
            "carrier": "",
            "method": "pattern_guard",
            "warning": f"Phone '{raw}' looks fake, incomplete, or reserved test digits.",
        }

    # Optional phonenumbers library check (international E.164 structural accuracy)
    parsed_e164 = f"+{digits}" if raw.startswith("+") else digits
    parsed_country = ""
    structural_ok = bool(re.fullmatch(r"\+?[\d\s().-]{7,22}", raw))
    try:
        import phonenumbers  # type: ignore
        from phonenumbers import geocoder, carrier as pn_carrier  # type: ignore
        region = None if raw.startswith("+") else "US"
        num_obj = phonenumbers.parse(raw, region)
        structural_ok = phonenumbers.is_possible_number(num_obj) and phonenumbers.is_valid_number(num_obj)
        if structural_ok:
            parsed_e164 = phonenumbers.format_number(num_obj, phonenumbers.PhoneNumberFormat.E164)
            parsed_country = geocoder.description_for_number(num_obj, "en") or ""
            pn_carr = pn_carrier.name_for_number(num_obj, "en") or ""
        else:
            pn_carr = ""
    except ImportError:
        pn_carr = ""
    except Exception:
        structural_ok = False
        pn_carr = ""

    if not structural_ok:
        return {
            "provided": True,
            "valid": False,
            "e164": parsed_e164,
            "country": parsed_country,
            "carrier": pn_carr,
            "method": "structural_validation",
            "warning": f"Phone '{raw}' failed international number structure validation.",
        }

    # Optional Abstract Phone API check (Phone Intelligence v1 or legacy Phone Validation)
    api_key = (os.getenv("ABSTRACT_PHONE_API_KEY") or os.getenv("ABSTRACT_API_KEY") or "").strip()
    if api_key:
        try:
            resp = None
            for endpoint in (
                "https://phoneintelligence.abstractapi.com/v1/",
                "https://phonevalidation.abstractapi.com/v1/",
            ):
                resp = requests.get(endpoint, params={"api_key": api_key, "phone": parsed_e164}, timeout=5)
                if resp.status_code == 200 or resp.status_code not in (401, 403, 404):
                    break
            if resp is not None and resp.status_code == 200:
                pdata = resp.json()
                if "phone_validation" in pdata or "phone_carrier" in pdata:
                    pval = pdata.get("phone_validation") or {}
                    pfmt = pdata.get("phone_format") or {}
                    ploc = pdata.get("phone_location") or {}
                    pcarr = pdata.get("phone_carrier") or {}
                    is_valid_api = bool(pval.get("is_valid", structural_ok))
                    return {
                        "provided": True,
                        "valid": is_valid_api,
                        "e164": pfmt.get("international") or parsed_e164,
                        "country": ploc.get("country_name") or parsed_country,
                        "carrier": pcarr.get("name") or pn_carr or "",
                        "line_type": pcarr.get("line_type") or "",
                        "method": "abstract_phone_api",
                        "warning": "" if is_valid_api else f"Abstract Phone API rejected '{raw}' as invalid/disconnected.",
                    }
                is_valid_api = bool(pdata.get("valid", False))
                country_info = pdata.get("country") or {}
                country_name = country_info.get("name") if isinstance(country_info, dict) else str(country_info)
                return {
                    "provided": True,
                    "valid": is_valid_api,
                    "e164": (pdata.get("format") or {}).get("international", parsed_e164),
                    "country": country_name or parsed_country,
                    "carrier": pdata.get("carrier") or pn_carr or "",
                    "line_type": pdata.get("type") or "",
                    "method": "abstract_phone_api",
                    "warning": "" if is_valid_api else f"Abstract Phone API rejected '{raw}' as invalid/disconnected.",
                }
        except Exception:
            pass

    return {
        "provided": True,
        "valid": True,
        "e164": parsed_e164,
        "country": parsed_country,
        "carrier": pn_carr,
        "method": "phonenumbers_e164",
        "warning": "",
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


def verify_email_and_domain(email: str, website: str = "", phone: str = "") -> Dict:
    """Verify email syntax, 200+ disposable/freemail list, Abstract API, live DNS + MX records, phone, and website."""
    from concurrent.futures import ThreadPoolExecutor

    clean_email = (email or "").strip()
    syntax_valid = bool(re.fullmatch(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", clean_email))
    domain = clean_email.rsplit("@", 1)[-1].lower() if "@" in clean_email else ""
    warnings: List[str] = []

    is_disposable_or_test = (
        not domain
        or domain in _DISPOSABLE_OR_TEST_DOMAINS
        or domain.endswith((".test", ".invalid", ".local", ".localhost", ".example"))
    )
    if not syntax_valid:
        warnings.append("Invalid email syntax.")
    if is_disposable_or_test and domain:
        warnings.append(f"Domain '{domain}' is a disposable, placeholder, or test domain.")

    is_freemail = domain in _FREE_WEBMAIL_DOMAINS
    if is_freemail:
        warnings.append(f"Email uses free webmail ({domain}) instead of a corporate domain.")

    target_website = (website or "").strip()
    if not target_website and domain and not is_freemail and not is_disposable_or_test:
        target_website = f"https://{domain}"

    dns_a_valid = False
    mx_hosts: List[str] = []
    abstract_email: Dict[str, Any] = {"configured": False, "deliverability": "SKIPPED"}
    phone_check: Dict[str, Any] = {"provided": False, "valid": None}
    website_data: Dict[str, Any] = {"live": False, "url": ""}

    def _check_dns_a() -> bool:
        try:
            socket.getaddrinfo(domain, None)
            return True
        except Exception:
            return False

    with ThreadPoolExecutor(max_workers=5) as pool:
        fut_dns = pool.submit(_check_dns_a) if (syntax_valid and domain and not is_disposable_or_test) else None
        fut_mx = pool.submit(_lookup_mx_doh, domain) if (syntax_valid and domain and not is_disposable_or_test) else None
        fut_abs = pool.submit(verify_email_abstract_api, clean_email) if (syntax_valid and not is_disposable_or_test) else None
        fut_phone = pool.submit(verify_phone_number, phone)
        fut_site = pool.submit(check_website_live, target_website) if target_website else None

        if fut_dns:
            dns_a_valid = fut_dns.result()
        if fut_mx:
            mx_hosts = fut_mx.result()
        if fut_abs:
            abstract_email = fut_abs.result()
        phone_check = fut_phone.result()
        if fut_site:
            website_data = fut_site.result()

    if syntax_valid and domain and not is_disposable_or_test:
        if not mx_hosts and not dns_a_valid:
            warnings.append(f"Domain '{domain}' failed DNS & MX lookup (domain does not exist).")
        elif not mx_hosts:
            warnings.append(f"No MX mail server records found for '{domain}'.")

    if abstract_email.get("configured"):
        if abstract_email.get("is_disposable_email"):
            is_disposable_or_test = True
            warnings.append(f"Abstract API flagged '{clean_email}' as disposable.")
        if abstract_email.get("deliverability") == "UNDELIVERABLE":
            warnings.append(f"Abstract API confirmed '{clean_email}' is UNDELIVERABLE.")

    if phone_check.get("provided") and phone_check.get("valid") is False:
        warnings.append(phone_check.get("warning") or "Phone number failed validation.")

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
        "abstract_email": abstract_email,
        "phone_check": phone_check,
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
    phone: str = "",
) -> Dict:
    """Perform strict multi-layer live lead verification (Email 4-layer + Abstract API + Phone + DNS/MX + Website + Web Intel)."""
    email_check = verify_email_and_domain(email, website=website, phone=phone)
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
    abs_email = email_check.get("abstract_email") or {}
    abs_undeliverable = abs_email.get("configured") and abs_email.get("deliverability") == "UNDELIVERABLE"
    phone_check = email_check.get("phone_check") or {"provided": False, "valid": None}
    phone_failed = bool(phone_check.get("provided") and phone_check.get("valid") is False)
    phone_ok = bool(phone_check.get("provided") and phone_check.get("valid") is True)

    score = 0
    if email_check["email_syntax_valid"] and not is_bad_domain and not abs_undeliverable:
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
    if phone_ok:
        score += 15

    final_score = min(100, score)

    if (
        not email_check["email_syntax_valid"]
        or is_bad_domain
        or abs_undeliverable
        or (not mx_ok and not dns_ok)
        or phone_failed
    ):
        verified_status = "UNVERIFIED_OR_FAKE"
    elif email_check["is_freemail"] and not website_live and not phone_ok:
        verified_status = "VERIFIED_FREEMAIL" if final_score >= 40 else "UNVERIFIED_OR_FAKE"
    elif email_check["is_freemail"]:
        verified_status = "VERIFIED_FREEMAIL"
    else:
        verified_status = "VERIFIED_CORPORATE" if final_score >= 60 or (mx_ok and website_live) else "UNVERIFIED_OR_FAKE"

    is_real = verified_status in ("VERIFIED_CORPORATE", "VERIFIED_FREEMAIL")
    checks_breakdown = [
        {"check": "Email Syntax & Blocklist", "passed": bool(email_check["email_syntax_valid"] and not is_bad_domain)},
        {"check": "DNS MX / A Record", "passed": bool(mx_ok or dns_ok)},
        {"check": "Live Company Website", "passed": website_live},
        {"check": "Abstract Email API", "passed": (not abs_undeliverable) if abs_email.get("configured") else None},
        {"check": "Phone Number Validation", "passed": phone_check.get("valid")},
        {"check": "Web / Wikipedia Footprint", "passed": bool(wiki_found or ddg_found or news_count > 0)},
    ]

    return {
        "verified_status": verified_status,
        "is_real_lead": is_real,
        "http_code": 200 if is_real else 422,
        "verification_score": final_score,
        "email_syntax_valid": email_check["email_syntax_valid"],
        "domain": email_check["domain"],
        "is_disposable_or_test": is_bad_domain,
        "is_freemail": email_check["is_freemail"],
        "dns_a_valid": dns_ok,
        "mx_records_found": mx_ok,
        "mx_hosts": email_check["mx_hosts"],
        "abstract_email": abs_email,
        "phone": phone_check.get("e164") or (phone or "").strip(),
        "phone_valid": phone_check.get("valid"),
        "phone_country": phone_check.get("country", ""),
        "phone_carrier": phone_check.get("carrier", ""),
        "website_checked": resolved_site,
        "website_live": website_live,
        "website_title": email_check.get("website_data", {}).get("title", ""),
        "tech_stack_detected": enrichment.get("tech_stack_detected", []),
        "wikipedia_found": wiki_found,
        "wikipedia_url": enrichment.get("wikipedia_summary", {}).get("url", ""),
        "news_count": news_count,
        "data_sources": enrichment.get("data_sources", []),
        "checks_breakdown": checks_breakdown,
        "warnings": email_check["warnings"],
        "enrichment": enrichment,
    }
