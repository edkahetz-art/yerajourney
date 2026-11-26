"""Kupima ubora wa lead na kuamua kama ni Mtalii au Wakala."""
from __future__ import annotations

from datetime import datetime, timezone

from . import config
from .sources import RawLead

TOURIST = "Mtalii"
AGENT = "Wakala"


def classify(lead: RawLead) -> str:
    t = f"{lead.title} {lead.text}".lower()
    if "travelagents" in lead.source.lower() or any(w in t for w in config.AGENT_WORDS):
        return AGENT
    return TOURIST


def score(lead: RawLead, now: datetime | None = None) -> int:
    """Alama kubwa = lead bora. Alama <= 0 = sio lead (itatupwa)."""
    now = now or datetime.now(timezone.utc)
    t = f"{lead.title} {lead.text}".lower()

    if not any(p in t for p in config.PLACE_WORDS):
        return 0
    if any(n in t for n in config.NEGATIVE_WORDS):
        return 0

    s = sum(w for k, w in config.INTENT_WORDS.items() if k in t)
    s += min(sum(1 for p in config.PLACE_WORDS if p in t), 4)  # sehemu nyingi = mpango halisi
    if "?" in lead.title:
        s += 2  # anauliza swali = anahitaji msaada

    if lead.created:
        age = (now - lead.created).days
        if age > config.MAX_AGE_DAYS:
            return 0
        s += max(0, 5 - age // 2)  # mpya zaidi = alama zaidi

    comments = lead.extra.get("comments")
    if comments is not None and comments < 5:
        s += 2  # bado hajajibiwa sana — nafasi nzuri ya kuwa wa kwanza

    return s
