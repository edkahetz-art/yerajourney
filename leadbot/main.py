"""Endesha: python -m leadbot.main  — inatafuta, inapima, inachagua leads 5 mpya, inahifadhi na kutuma ripoti."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from . import config, notify, sources
from .outreach import draft
from .scoring import AGENT, TOURIST, classify, score

ROOT = Path(__file__).resolve().parent.parent
SEEN_FILE = ROOT / "data" / "seen.json"
LEADS_DIR = ROOT / "leads"
CSV_FILE = LEADS_DIR / "all_leads.csv"


def lead_id(url: str) -> str:
    return hashlib.sha1(url.split("?")[0].rstrip("/").lower().encode()).hexdigest()[:16]


def load_seen() -> set[str]:
    return set(json.loads(SEEN_FILE.read_text())) if SEEN_FILE.exists() else set()


def save_seen(seen: set[str]) -> None:
    SEEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    SEEN_FILE.write_text(json.dumps(sorted(seen), indent=0))


def collect() -> list[sources.RawLead]:
    raw: list[sources.RawLead] = []
    for q in config.TOURIST_QUERIES:
        print(f"Reddit (watalii): {q}")
        raw += sources.search_reddit(q, config.SUBREDDITS)
    for q in config.AGENT_QUERIES:
        print(f"Web (mawakala): {q}")
        raw += sources.search_web(q)
        raw += sources.search_reddit(q)
    for q in config.TOURIST_QUERIES[:4]:
        print(f"Web (watalii): {q}")
        raw += sources.search_web(q)
    return raw


def pick(raw: list[sources.RawLead], seen: set[str], n: int) -> list[dict]:
    """Chagua n bora, ukijaribu kuchanganya watalii na mawakala."""
    uniq: dict[str, dict] = {}
    for r in raw:
        lid = lead_id(r.url)
        if lid in seen or lid in uniq:
            continue
        s = score(r)
        if s <= 0:
            continue
        uniq[lid] = {"id": lid, "score": s, "type": classify(r), "lead": r}
    ranked = sorted(uniq.values(), key=lambda x: x["score"], reverse=True)

    agents = [x for x in ranked if x["type"] == AGENT]
    tourists = [x for x in ranked if x["type"] == TOURIST]
    chosen = agents[:2] + tourists[:n - len(agents[:2])]
    if len(chosen) < n:  # jaza nafasi zilizobaki na zilizo bora
        chosen += [x for x in ranked if x not in chosen][: n - len(chosen)]
    return sorted(chosen, key=lambda x: x["score"], reverse=True)


def render(chosen: list[dict], day: str) -> str:
    lines = [f"LEADS ZA LEO ({day}) — {len(chosen)} leads", "=" * 50, ""]
    for i, c in enumerate(chosen, 1):
        r = c["lead"]
        when = r.created.strftime("%Y-%m-%d") if r.created else "-"
        lines += [
            f"{i}. [{c['type']}] {r.title}",
            f"   Alama: {c['score']} | Chanzo: {r.source} | Tarehe: {when} | Mwandishi: {r.author or '-'}",
            f"   Link: {r.url}",
            f"   Muhtasari: {(r.text or '').strip().replace(chr(10), ' ')[:300]}",
            "   Ujumbe wa kutuma (rasimu):",
            *["     " + ln for ln in draft(c["type"], r.title).splitlines()],
            "",
        ]
    if not chosen:
        lines.append("Hakuna leads mpya leo. Bot itajaribu tena kesho.")
    return "\n".join(lines)


def save(chosen: list[dict], report: str, day: str) -> None:
    LEADS_DIR.mkdir(parents=True, exist_ok=True)
    (LEADS_DIR / f"{day}.md").write_text(f"```text\n{report}\n```\n")
    new_file = not CSV_FILE.exists()
    with CSV_FILE.open("a", newline="") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(["date", "type", "score", "title", "url", "source", "author", "status"])
        for c in chosen:
            r = c["lead"]
            w.writerow([day, c["type"], c["score"], r.title, r.url, r.source, r.author, "mpya"])


def run(n: int, dry: bool = False, raw: list[sources.RawLead] | None = None) -> list[dict]:
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    seen = load_seen()
    raw = collect() if raw is None else raw
    print(f"Matokeo ghafi: {len(raw)}")
    chosen = pick(raw, seen, n)
    report = render(chosen, day)
    print("\n" + report)
    if dry:
        return chosen
    save(chosen, report, day)
    save_seen(seen | {c["id"] for c in chosen})
    subject = f"Yera Journey: leads {len(chosen)} za {day}"
    notify.send_email(subject, report)
    notify.send_telegram(report)
    return chosen


def cli() -> None:
    p = argparse.ArgumentParser(description="Tafuta leads za utalii Tanzania")
    p.add_argument("-n", type=int, default=config.LEADS_PER_DAY, help="idadi ya leads (default 5)")
    p.add_argument("--dry-run", action="store_true", help="onyesha tu, usihifadhi wala kutuma")
    a = p.parse_args()
    run(a.n, a.dry_run)


if __name__ == "__main__":
    cli()
