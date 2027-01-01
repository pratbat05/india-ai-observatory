"""Decide whether a headline is state AI policy activity.

In scope: a target state's government, the Union government, or a body they run,
taking a concrete AI action.
Every rejection carries a reason and is written to data/rejected.csv.
"""
import re

from .config import STATES, WINDOW_END, WINDOW_START
from .normalise import jurisdiction, names_other_state, states_in

AI = re.compile(r"\bIndia ?AI\b|(?<![\w.])(A\.?I\.?|GenAI|Gen AI)(?![\w])|artificial intelligence|AI-|machine learning|"
                r"deepfake|synthetically generated|algorithmic|facial recognition|chatbot", re.I)
GOV = re.compile(r"\b(govt|government|state|cm|chief minister|minister|cabinet|assembly|budget|police|"
                 r"department|dept|depts|mission|policy|corporation|bmc|gcc|ghmc|bbmp|gba|secretariat|court|"
                 r"ministry|meity|indiaai|niti|rbi|sebi|trai|irdai|cci|ugc|aicte|cbse|centre|parliament|institute|school|schools|university|farmers|hospitals?|task force|committee|mou|authority|"
                 r"commission|board|metro|traffic|kite|t-hub|elcot|tidco|keonics|collector|district|bill|"
                 r"centre of excellence|center of excellence|coe|ai city|health|education)\b", re.I)
ACTION = re.compile(r"\b(launch\w*|announc\w*|sign\w*|inks?|inked|unveil\w*|approv\w*|clear\w*|set up|sets up|"
                    r"setting up|to set|establish\w*|roll\w*|deploy\w*|introduc\w*|allocat\w*|plans?|propos\w*|"
                    r"releas\w*|form\w*|constitut\w*|partner\w*|mou|pact|tie-?up|ties up|collaborat\w*|adopt\w*|"
                    r"us(?:e|es|ing)|draft\w*|notif\w*|pass\w*|ban\w*|mandat\w*|inaugurat\w*|creat\w*|"
                    r"gets?|build\w*|develop\w*|implement\w*|train\w*|pilot\w*|integrat\w*|invest\w*|"
                    r"to (?:be|have|get|host|offer|boost|help|monitor|track|detect)|earmark\w*|start\w*|"
                    r"begin\w*|install\w*|appoint\w*|issu\w*|guidelines|first|consult\w*|recommend\w*|regulat\w*|review\w*|consider\w*|rules?|framework|report|scrap\w*|cancel\w*|withdr\w*|nod|rename\w*|expand\w*|explor\w*|call for|ai-(?:powered|based|driven|enabled))\b",
                    re.I)
COMMENTARY = re.compile(r"\b(opinion|editorial|explained|explainer|interview|podcast|column|"
                        r"why|what is|how ai|lottery|result|exam date|admission|salary|"
                        r"here's|things to know|webinar|conference on)\b|\?", re.I)

# Run by the Centre or a company despite a state or city in the name.
NOT_STATE = re.compile(r"University of Hyderabad|\bUoH\b|\bIIT\b|\bIIIT\b|\bNIT\b|South Central", re.I)
# "Karnataka launches ..." means the government; "Hyderabad launches ..." may not.
_NAMES = "|".join(re.escape(n) for n in [*STATES, "Tamilnadu", "K'taka", "UP", "TN", "T.N."])
STATE_ACTS = re.compile(rf"(?:^|[:,|] ?)(?:{_NAMES}) (?:to |will |cabinet |plans? )?" + ACTION.pattern)
LEAD = re.compile(rf"(?:^|After \w+, )({_NAMES}) (?:also|govt|government|scraps)")


def _single_state(title, states):
    """Two states named: keep only if one is clearly the actor."""
    if len(states) == 1:
        return states[0]
    m = LEAD.search(title)
    return states_in(m.group(1))[0] if m else ""


def classify(title, iso_date):
    """Return (state, '') when in scope, else ('', reason)."""
    if not iso_date:
        return "", "no_date"
    if not WINDOW_START.isoformat() <= iso_date <= WINDOW_END.isoformat():
        return "", "outside_window"
    if not AI.search(title):
        return "", "no_ai_term"
    states = jurisdiction(title)
    if not states:
        return "", "other_state" if names_other_state(title) else "state_not_in_headline"
    state = _single_state(title, states)
    if not state:
        return "", "several_states"
    if COMMENTARY.search(title):
        return "", "commentary_or_noise"
    if NOT_STATE.search(title) and not STATE_ACTS.search(title):
        return "", "central_or_private_body"
    if not GOV.search(title) and not STATE_ACTS.search(title):
        return "", "no_government_actor"
    if not ACTION.search(title):
        return "", "no_concrete_action"
    return state, ""
