"""Rule-based tags. Rules only add a tag when the event's own text supports it.

The primary domain, SAFL lens and stage come from data/annotations.csv. Everything here is
deterministic so the same text always gets the same tags.
"""
import re

DOMAINS = {"GOV": "Technical AI governance", "SAF": "AI safety and security", "EVA": "AI evaluation and assurance",
           "DEV": "AI development and infrastructure", "ECO": "Economic impacts", "PSY": "Psycho-social impacts",
           "POL": "AI policy and institutional capacity", "TAL": "AI talent and research ecosystem"}
LENS = {"A": "Assessment", "D": "Development", "C": "Control"}
STAGES = ["Proposed", "Announced", "MoU signed", "Approved", "Funded", "Under development", "Operational",
          "Expanded", "Completed", "Discontinued", "Unclear"]
STAGE_CODES = {"mou": "MoU signed", "signed": "MoU signed", "launched": "Operational"}
INVOLVEMENT = ["Direct government initiative", "Government-funded", "Government-regulated", "Government partnership",
               "Government-supported", "Non-government initiative", "Unclear"]

_SECONDARY = {
    "GOV": r"regulat|guideline|\bBill\b|\brules\b|responsible AI|accountab|disclosure",
    "SAF": r"safety test|Safety Institute|cyber ?(attack|threat|defence|security)|kill switch|misuse|deepfake",
    "EVA": r"safety test|model risk|\bbias\b|evaluat|explain AI decisions|audit",
    "DEV": r"data cent(re|er)|compute|GPU|foundation model|language model|AI models",
    "ECO": r"\bjobs?\b|startups?|MSMEs|investment|small firms",
    "PSY": r"children's use|wellbeing|public trust|non-AI channels",
    "POL": r"\bmission\b|ministry|inter-ministerial|roadmap|department",
    "TAL": r"universit|cent(re|er) of excellence|train(ing)?\b|skill|students|curriculum|teachers",
}
_ACTIVITY = [
    ("Regulation and legislation", r"\bBill\b|\brules\b|\bnorms\b|guidelines|notices|framework that|Regulation|dedicated AI law|risk framework|mandatory human involvement|would need approval|disclosure for AI"),
    ("Policy formulation", r"\bpolicy\b|roadmap|vision|consultation|governance plan|AI tax|strategy|\bAI Mission\b(?! 2)|AI-led plan"),
    ("Institutional establishment", r"AI university|Innovation Cent(re|er)|establish an Artificial Intelligence Mission|AI ministry|portfolio|centre of excellence|AI centre|\buniversity\b.*(Bill|announced|set up)|committee|working group|governance group|special purpose|Command Centre|missions?\b.*(establish|approved)|launched Aikam|IPS team"),
    ("Funding and resource allocation", r"compute subsidy|ELEVATE NxT|support 50 AI startups|budget|₹[\d,.]+ (lakh )?crore (programme|for|to|of investment|into)|allocated|sanctioned|GPU-as-a-Service"),
    ("Education and skilling", r"train(ing)?\b|skill|school|curriculum|course|students|teachers|literacy|ITIs|learning app|career guidance|job fair"),
    ("Public-sector deployment", r"chatbot|attendance|police|policing|cameras|hospitals|government services|surveillance|farmers|helpline|emergency|traffic|welfare|citizen services|government departments|dialysis|AI to (test|identify|track|detect)|AI tool|AI-(powered|based|enabled|integrated) (platform|portal|system|driving|farming|internal|examination)|AI (clinic|platform|system|assistive|solutions|sandbox)|AI-(powered|driven) (single-window|grievance|digital)|AI face recognition|AI screening|AI to help|advisory|registration"),
    ("Procurement and partnerships", r"MoU|partner|pact|tender|picked|won a|tied up|teamed up|statement of intent"),
    ("Evaluation and auditing", r"attack simulations|panel reported|safety tests|\bbias\b|model risk|compliance challenge|financial reporting|assess AI"),
    ("Infrastructure development", r"data centre|data center|AI City|AI hub|compute|\bpark\b|GPU|AI labs"),
    ("Research and development", r"foundation models|language models?|AI models?|research|R&D|cancer care"),
    ("International collaboration", r"Deakin|Dubai|ElevenLabs|AstraZeneca|international"),
]
_SECTOR = [
    ("Healthcare", r"health|hospital|clinic|dialysis|cancer|outpatient|AYUSH|ICMR|diagnostic"),
    ("Agriculture", r"farm|crop|paddy|dairy|cattle|fish pond|market yards|agri"),
    ("Finance", r"\bbanks?\b|RBI|SEBI|insurance|stock market|financial|payments"),
    ("Higher education", r"universit|college|IIM|engineering"),
    ("School education", r"school|Class \d|teachers"),
    ("Defence and security", r"police|policing|cyber|crime"),
    ("Transport", r"traffic|road|driving"),
    ("Energy", r"power grid"),
    ("Manufacturing", r"handloom|equipment|robotics and AI (hub|park)"),
    ("Telecom", r"telecom|\bTRAI\b|anti-spam"),
    ("Labour and employment", r"\bjobs?\b|ITIs|vocational|apprentice"),
    ("Public administration", r"government services|citizen|governance|departments|attendance|helpline|registration|welfare|ration"),
]


def domain_tags(primary, text):
    return [DOMAINS[c] for c, p in _SECONDARY.items() if c != primary and re.search(p, text, re.I)][:3]


def activities(text):
    return [name for name, p in _ACTIVITY if re.search(p, text, re.I)][:3] or ["Not classified"]


def sector(text):
    return next((name for name, p in _SECTOR if re.search(p, text, re.I)), "Other")


def stage(code):
    name = STAGE_CODES.get(code, code.capitalize())
    if name not in STAGES:
        raise ValueError(f"unknown stage '{code}'")
    return name


def scope_relevance(domain, lens, acts, text):
    """Direct only for SAFL's core: governance, safety, evaluation, impacts, or state capacity to govern AI."""
    if lens or domain in ("GOV", "SAF", "EVA", "ECO", "PSY"):
        return "Direct"
    if domain == "POL" and {"Policy formulation", "Institutional establishment"} & set(acts):
        return "Direct"
    return "Contextual"


def involvement(state, stage_name, acts, types, text):
    if "Regulation and legislation" in acts and "Regulatory body" in types or re.search(r"High Court", text):
        return "Government-regulated"
    private = {"Private company", "Startup", "Civil society", "International organisation", "University"} & types
    if re.match(r"(Adani|KP Group|Reliance|Telecom operators)", text):
        return "Non-government initiative"
    if private:
        return "Government partnership"
    return "Direct government initiative"


def funding(text, stage_name, domain):
    """Amounts stated in the event text, in full units, with what kind of money it is."""
    m = re.search(r"(₹|\$)([\d,.]+) ?(lakh crore|crore|billion)", text)
    if not m:
        return "", "", ""
    unit = {"lakh crore": 1e12, "crore": 1e7, "billion": 1e9}[m[3]]
    amount = int(round(float(m[2].replace(",", "")) * unit))
    if stage_name == "Discontinued":
        status = "Cancelled"
    elif stage_name in ("Approved", "Funded"):
        status = "Investment target" if "target" in text else "Approved or allocated, as reported"
    elif domain == "DEV" and stage_name in ("MoU signed", "Proposed", "Announced"):
        status = "Proposed investment, not public spending"
    else:
        status = "Stated, not confirmed as allocated"
    return amount, "INR" if m[1] == "₹" else "USD", status
