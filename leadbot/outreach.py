"""Rasimu za ujumbe wa kuwasiliana na lead (wewe unatuma mwenyewe)."""
from __future__ import annotations

from .scoring import AGENT

COMPANY = "Yera Journey"

TOURIST_TEMPLATE = """Hi! I saw your post about "{title}". I'm a licensed local tour operator based in Tanzania ({company}).
Happy to share honest advice on routes, best season and realistic budgets — no pressure to book.
If useful, I can send a free sample itinerary tailored to your dates and group size. Karibu Tanzania!"""

AGENT_TEMPLATE = """Hello, I came across "{title}". {company} is a Tanzania-based ground handler offering
airport meet & greet / ushering, transfers, safaris (Serengeti, Ngorongoro, Tarangire), Kilimanjaro treks and Zanzibar stays.
We work with agencies on net B2B rates with 24/7 on-ground support. Could I send our rate sheet and a sample program?"""


def draft(lead_type: str, title: str) -> str:
    tpl = AGENT_TEMPLATE if lead_type == AGENT else TOURIST_TEMPLATE
    return tpl.format(title=title.strip()[:90], company=COMPANY)
