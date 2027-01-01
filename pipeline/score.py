"""Significance: an editorial reading-order aid, worked out by a fixed rubric.

Each dimension is 0-5. The weights are in config/settings.yaml. No model picks a number:
each points to a stated fact (stage, activity, scope, amount), and the rationale says which.
"""
import re

from .config import SETTINGS, UNION

W = SETTINGS["scoring"]["weights"]
_PROGRESS = {"Proposed": 0, "Announced": 1, "MoU signed": 1, "Approved": 2, "Funded": 3, "Under development": 3,
             "Operational": 4, "Expanded": 5, "Completed": 5, "Discontinued": 0, "Unclear": 0}
_COMMIT = {"Proposed": 1, "Announced": 2, "MoU signed": 2, "Approved": 5, "Funded": 5, "Under development": 4,
           "Operational": 4, "Expanded": 5, "Completed": 5, "Discontinued": 3, "Unclear": 0}
_CAPACITY = {"Institutional establishment": 5, "Regulation and legislation": 5, "Policy formulation": 4,
             "Infrastructure development": 4, "Research and development": 4, "Evaluation and auditing": 4,
             "Education and skilling": 3, "Funding and resource allocation": 3, "Public-sector deployment": 2,
             "International collaboration": 2, "Procurement and partnerships": 1, "Not classified": 1}


def _scale(e):
    amount = (e["funding_amount"] or 0) * (85 if e["funding_currency"] == "USD" else 1)
    people = re.search(r"([\d.]+) (lakh|million) (students|young|youth|teachers|minority)", e["event_summary"])
    if re.search(r"hackathon|summit|ceremony|challenge|\b\d{1,2} startups", e["event_summary"], re.I):
        return 1, "a single event or small cohort"
    if e["state"] == UNION:
        if {"Regulation and legislation", "Policy formulation", "Institutional establishment"} & set(e["activity_types"]):
            return 5, "a rule, policy or body with national reach"
        return 4, "a national programme"
    if amount >= 1e11:
        return 5, "a stated value of ₹10,000 crore or more"
    if people or amount >= 1e10:
        return 4, "a stated reach of a lakh people or more" if people else "a stated value of ₹1,000 crore or more"
    if re.search(r"Lucknow University|Rampur|one |festival|LD College|police station|clinic|IIM ", e["event_summary"], re.I):
        return 2, "one site or district"
    return 3, "statewide or multi-site scope"


def score(e):
    """Adds the five dimension scores, total, category and rationale to event e."""
    scale, why_scale = _scale(e)
    commitment = _COMMIT[e["implementation_stage"]]
    if e["government_involvement"] == "Non-government initiative":
        commitment = min(commitment, 1)
    acts = e["activity_types"]
    top = max(acts, key=_CAPACITY.get)
    capacity = _CAPACITY[top]
    if e["safl_lens"]:
        strategic, why = 5, f"it bears on {' and '.join(e['safl_lens']).lower()} of AI systems"
    elif e["scope_relevance"] == "Direct":
        strategic, why = 3, "it bears on how AI is governed or on its wider impact"
    else:
        strategic, why = 1, "it is ecosystem activity outside SAFL's core areas"
    progress = _PROGRESS[e["implementation_stage"]]
    dims = {"scale": scale, "commitment": commitment, "capacity": capacity, "strategic": strategic, "progress": progress}
    total = round(sum(W[k] * v / 5 for k, v in dims.items()))
    s = SETTINGS["scoring"]
    e.update({f"score_{k}": v for k, v in dims.items()})
    e["significance_score"] = total
    e["significance_category"] = "High" if total >= s["high"] else "Medium" if total >= s["medium"] else "Low"
    e["significance_rationale"] = (f"Scale {scale}/5: {why_scale}. Commitment {commitment}/5 and progress {progress}/5: "
                                   f"stage is {e['implementation_stage'].lower()}. Capacity {capacity}/5: {top.lower()}. "
                                   f"Strategic {strategic}/5: {why}.")
    return e
