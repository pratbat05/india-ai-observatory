"""States and dates: the two fields people get wrong."""
import re
from datetime import date, timezone
from email.utils import parsedate_to_datetime

from .config import LIGHT, OTHER_STATES, STATES, UNION, UNION_ALIASES


def _pattern(alias):
    # Short forms (UP, TN) match in capitals only, so "sets up" is not Uttar Pradesh.
    flags = 0 if len(alias.replace(".", "")) <= 3 else re.I
    return re.compile(r"(?<![\w.])" + re.escape(alias) + r"(?![\w])(?!-based)", flags)


_STATES = {s: [_pattern(a) for a in aliases] for s, aliases in STATES.items()}
_OTHERS = [_pattern(s) for s in OTHER_STATES]
# "Centre of Excellence" and "data centre" are not the Union government.
_UNION = [_pattern(a) for a in UNION_ALIASES if a != "Centre"] + [
    re.compile(r"(?<![\w])(?<!Data )(?<!AI )Centre(?!\w)(?! (?:of|for|in|at|to be|with|on)\b)")]


def states_in(text):
    """Canonical target states named in text, in order of first mention."""
    hits = {}
    for state, patterns in _STATES.items():
        starts = [m.start() for p in patterns if (m := p.search(text))]
        if starts:
            hits[state] = min(starts)
    return sorted(hits, key=hits.get)


def names_other_state(text):
    return any(p.search(text) for p in _OTHERS)


def jurisdiction(text):
    """Target states named, else the Union when it is named and no other state is."""
    found = states_in(text)
    if found and set(found) <= set(LIGHT) and re.search(r"\bUnion Minister\b", text):
        return [UNION]  # a Union minister acting in Jaipur or Delhi is national action
    if found or names_other_state(text):
        return found
    return [UNION] if any(p.search(text) for p in _UNION) else []


def parse_date(raw):
    """Return (iso_date, precision); precision is day, month, year or unknown.

    A missing or unreadable date stays empty. It is never replaced with today's date.
    """
    raw = (raw or "").strip()
    if not raw:
        return "", "unknown"
    try:
        d = parsedate_to_datetime(raw)
        if d.tzinfo:
            d = d.astimezone(timezone.utc)
        return d.date().isoformat(), "day"
    except (TypeError, ValueError):
        pass
    if m := re.fullmatch(r"(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?", raw):
        y, mo, da = m.groups()
        try:
            date(int(y), int(mo or 1), int(da or 1))
        except ValueError:
            return "", "unknown"
        return raw, "day" if da else "month" if mo else "year"
    return "", "unknown"
