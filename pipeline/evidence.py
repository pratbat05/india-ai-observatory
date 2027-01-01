"""Evidence tier and verification status, and verbatim excerpts from official text."""
import re

from .dedupe import tokens

TIERS = {"E1": "Primary official document", "E2": "Official announcement", "E3": "Independent reporting",
         "E4": "Preliminary or weak"}
STATUSES = ["Verified", "Partially verified", "Pending verification", "Source inaccessible", "Contradicted"]

# Newsrooms with named editorial desks. Anything not listed falls to E4, which is the cautious default.
ESTABLISHED = re.compile(
    r"The Hindu|Hindustan Times|Indian Express|Times of India|Economic Times|^ET |BusinessLine|Business Standard|"
    r"Mint|Moneycontrol|Deccan Herald|Deccan Chronicle|Telangana Today|DT Next|ThePrint|The Print|The News Minute|"
    r"Reuters|Bloomberg|BBC|NDTV|India Today|News18|CNBC|Financial Express|Free Press Journal|ANI|PTI|MediaNama|"
    r"Outlook|The Week|Scroll|The Wire|The Quint|Fortune India|Forbes India|Odisha ?TV|Storyboard18|Business Today|"
    r"Mathrubhumi|Onmanorama|The South First|Siasat|DD News|News On AIR|Akashvani|Medianama|Newslaundry|TechCrunch|"
    r"The Tribune|The Statesman|Telegraph|Business World|BW |Ahmedabad Mirror|DeshGujarat|Zee Business|WION|Firstpost", re.I)
PRESS_RELEASE = re.compile(r"press-release|prnewswire|businesswire|business-wire|ani-press|/pr/|newsvoir|aithority", re.I)


def is_official(url):
    """Government sites, except the public broadcasters, which are news outlets."""
    host = url.split("/")[2] if "//" in url else ""
    return host.endswith(".gov.in") and not host.startswith(("ddnews.", "newsonair.", "www.newsonair."))


def source_tier(publisher, url):
    if is_official(url):
        return "E2"
    if PRESS_RELEASE.search(url):
        return "E4"
    return "E3" if ESTABLISHED.search(publisher) else "E4"


def excerpt(text, title, limit=420):
    """The sentence of official text that best matches the title, verbatim.

    Returns "" when even the best sentence shares under 35% of the title's words, because then
    the page has not been shown to support the headline.
    """
    want = set(tokens(title))
    # Start after the page furniture: the PIB dateline, or IndiaAI's reading-time stamp.
    text = re.split(r"by PIB [A-Z][a-z]+ |Min Read [A-Z][a-z]{2} \d{1,2}, \d{4} ", text, maxsplit=1)[-1]
    parts = [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z“\"])", text) if len(s) > 60]
    if not parts or not want:
        return ""
    best = max(parts, key=lambda s: len(want & set(tokens(s))))
    if len(want & set(tokens(best))) / len(want) < 0.35:
        return ""
    return best if len(best) <= limit else best[:limit].rsplit(" ", 1)[0] + "…"


def assess(members):
    """(tier, status) for an event from its articles."""
    tiers = {m["source_tier"] for m in members}
    best = min(tiers)
    read_official = [m for m in members if m["verification_status"] == "Verified"]
    independent = {m["publisher"] for m in members if m["source_tier"] == "E3"}
    if read_official:
        return best, "Verified"
    if len(independent) >= 2:
        return best, "Partially verified"
    return best, "Pending verification"
