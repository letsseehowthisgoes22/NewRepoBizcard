import re
import phonenumbers
from nameparser import HumanName

from config import TITLE_KEYWORDS, COMPANY_KEYWORDS

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
URL_RE = re.compile(r"(?<!@)\b(?:https?://)?(?:www\.)?[A-Za-z0-9\.-]+\.[A-Za-z]{2,6}\b")

def _uniq(seq):
    out, seen = [], set()
    for x in seq:
        if x not in seen:
            out.append(x); seen.add(x)
    return out

def _extract_emails(text):
    emails = [m.group(0).lower().strip() for m in EMAIL_RE.finditer(text)]
    return _uniq(emails)

def _extract_urls(text):
    urls = [m.group(0).lower().strip() for m in URL_RE.finditer(text)]
    return _uniq(urls)

def _extract_phones(text):
    phones = set()
    for match in phonenumbers.PhoneNumberMatcher(text, "US"):
        try:
            e164 = phonenumbers.format_number(match.number, phonenumbers.PhoneNumberFormat.E164)
            phones.add(e164)
        except:
            pass
    return list(phones)

def parse_contact_fields(text):
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    emails = _extract_emails(text)
    phones = _extract_phones(text)
    urls = _extract_urls(text)

    # Candidates for name/company/title
    alpha_lines = [ln for ln in lines if re.search(r"[A-Za-z]", ln) and not EMAIL_RE.search(ln)]
    alpha_lines = [ln for ln in alpha_lines if not any(p in ln for p in phones)]  # crude

    # Company via email domain
    company = ""
    domain_main = None
    if emails:
        parts = emails[0].split("@")[1].split(".")
        if parts: domain_main = parts[0]
        if domain_main:
            for ln in alpha_lines:
                if domain_main.lower() in ln.lower():
                    company = ln; break
            if company and company in alpha_lines:
                alpha_lines.remove(company)

    # Title via keywords
    title = ""
    for ln in alpha_lines:
        for kw in TITLE_KEYWORDS:
            if kw.lower() in ln.lower():
                title = ln; break
        if title:
            break
    if title and title in alpha_lines:
        alpha_lines.remove(title)

    # Company via suffix if missing
    if not company:
        for ln in alpha_lines:
            for cw in COMPANY_KEYWORDS:
                if cw.lower() in ln.lower():
                    company = ln; break
            if company: break
        if company and company in alpha_lines:
            alpha_lines.remove(company)

    # Name guess
    name = ""
    if alpha_lines:
        # prefer 2-3 token HumanName-like
        scored = []
        for ln in alpha_lines:
            hn = HumanName(ln)
            score = 0
            if hn.first: score += 1
            if hn.last: score += 1
            if len(ln.split()) in (2,3): score += 1
            scored.append((score, ln))
        scored.sort(reverse=True)
        name = scored[0][1] if scored else alpha_lines[0]

    # Address: lines with digits that aren't phones/emails/urls
    addr_lines = []
    for ln in lines:
        if re.search(r"\d", ln) and not EMAIL_RE.search(ln) and ln.lower() not in urls:
            # avoid phone lines
            if not any(d in ln for d in phones):
                addr_lines.append(ln)
    address = ", ".join(_uniq(addr_lines))

    website = urls[0] if urls else ""

    return {
        "name": name,
        "title": title,
        "company": company,
        "emails": emails,
        "phones": phones,
        "address": address,
        "website": website,
    }
