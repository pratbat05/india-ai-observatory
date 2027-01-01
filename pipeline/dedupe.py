"""Collapse many reports of one announcement into one event.

Two articles join when they share a state, sit within WINDOW_DAYS, and their
headlines are similar after removing words every AI story has. Similarity is
TF-IDF cosine, so a rare shared word ("Sarvam", "25,000") counts far more than
"launches". Linkage is average, not single: one in-between headline cannot chain
two different announcements together.
"""
import math
import re
from collections import Counter
from datetime import date

WINDOW_DAYS = 10
# Chosen from a sweep against the reviewed events. 0.30 gave 0.97 precision / 0.23 recall.
# 0.16 gives 0.91 / 0.53. Lower still and different announcements start to merge.
THRESHOLD = 0.16
STOP = set("""a an and are as at be by for from has have in into is it its of on or that the this to with will
ai artificial intelligence govt government state new india indias first says said cm chief minister
launch launches launched announce announces set up sets plan plans powered based driven enabled news
karnataka telangana tamil nadu maharashtra kerala keralam uttar pradesh tn hindustan times""".split())


def tokens(title):
    t = title.lower().replace("’", "'").replace("'s", "")
    t = re.sub(r"(?<=\d)[,.](?=\d)", "", t)
    words = re.findall(r"[a-z]+|\d+", t)
    # Crude stem so "schools/school" and "signs/signed" meet.
    return [re.sub(r"(ing|ed|es|s)$", "", w) if len(w) > 4 else w for w in words if w not in STOP]


def _vectors(titles):
    bags = [Counter(tokens(t)) for t in titles]
    df = Counter(w for b in bags for w in b)
    out = []
    for b in bags:
        v = {w: (1 + math.log(c)) * math.log(1 + len(bags) / df[w]) for w, c in b.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1
        out.append({w: x / norm for w, x in v.items()})
    return out


def cosine(a, b):
    if len(b) < len(a):
        a, b = b, a
    return sum(x * b.get(w, 0) for w, x in a.items())


def cluster(rows):
    """rows need state, title, date (ISO day). Returns a list of lists of rows."""
    vecs = _vectors([r["title"] for r in rows])
    days = [date.fromisoformat(r["date"]).toordinal() for r in rows]
    groups = [[i] for i in range(len(rows))]
    while True:
        best, pair = THRESHOLD, None
        for x in range(len(groups)):
            for y in range(x + 1, len(groups)):
                a, b = groups[x], groups[y]
                if rows[a[0]]["state"] != rows[b[0]]["state"]:
                    continue
                span = [days[i] for i in a + b]
                if max(span) - min(span) > WINDOW_DAYS:
                    continue
                score = sum(cosine(vecs[i], vecs[j]) for i in a for j in b) / (len(a) * len(b))
                if score > best:
                    best, pair = score, (x, y)
        if not pair:
            return [[rows[i] for i in g] for g in groups]
        groups[pair[0]] += groups.pop(pair[1])
