import time
from datetime import datetime, timedelta, timezone

from leadbot import main, sources
from leadbot.scoring import AGENT, TOURIST, classify, score


def reddit_payload(items):
    return {"data": {"children": [{"data": d} for d in items]}}


NOW = time.time()

REDDIT = reddit_payload([
    {"title": "First time Tanzania safari - which operator do you recommend?",
     "selftext": "Planning Serengeti and Ngorongoro in July with my wife, then Zanzibar. Budget advice?",
     "permalink": "/r/travel/comments/a1/x/", "subreddit": "travel", "created_utc": NOW - 3600,
     "author": "u1", "num_comments": 1},
    {"title": "Our safaris are the best! Book with us", "selftext": "Tanzania tours, whatsapp us",
     "permalink": "/r/travel/comments/a2/x/", "subreddit": "travel", "created_utc": NOW, "author": "spam"},
    {"title": "Paris trip?", "selftext": "looking for advice", "permalink": "/r/travel/comments/a3/x/",
     "subreddit": "travel", "created_utc": NOW, "author": "u3"},
    {"title": "Travel agency looking for ground handler in Tanzania for group of clients",
     "selftext": "Need meet and greet at Kilimanjaro airport and Arusha transfers", "subreddit": "travelagents",
     "permalink": "/r/travelagents/comments/a4/x/", "created_utc": NOW - 7200, "author": "agent1", "num_comments": 0},
    {"title": "Old Kilimanjaro question?", "selftext": "recommend operator",
     "permalink": "/r/travel/comments/a5/x/", "subreddit": "travel", "created_utc": NOW - 60 * 86400, "author": "u5"},
])

DDG_HTML = """
<div class="result"><a class="result__a" href="//duckduckgo.com/l/?uddg=https%3A%2F%2Fforum.example.com%2Ft%2F123">
Looking for a DMC partner in Tanzania</a><div class="result__snippet">UK travel agency seeking B2B supplier for Zanzibar and Serengeti</div></div>
"""


def test_parse_and_score():
    leads = sources.parse_reddit(REDDIT, "q")
    assert len(leads) == 5
    scores = [score(l) for l in leads]
    assert scores[0] > 10          # mtalii halisi
    assert scores[1] == 0          # tangazo
    assert scores[2] == 0          # sio Tanzania
    assert scores[3] > 10          # wakala
    assert scores[4] == 0          # ya zamani
    assert classify(leads[0]) == TOURIST
    assert classify(leads[3]) == AGENT


def test_duckduckgo_parse():
    leads = sources.parse_duckduckgo(DDG_HTML, "q")
    assert leads[0].url == "https://forum.example.com/t/123"
    assert classify(leads[0]) == AGENT and score(leads[0]) > 0


def test_pick_dedup_and_mix():
    raw = sources.parse_reddit(REDDIT, "q") + sources.parse_duckduckgo(DDG_HTML, "q")
    raw += sources.parse_reddit(REDDIT, "q")  # duplicates
    chosen = main.pick(raw, set(), 5)
    assert len(chosen) == 3
    assert {c["type"] for c in chosen} == {AGENT, TOURIST}
    seen = {c["id"] for c in chosen}
    assert main.pick(raw, seen, 5) == []   # hakuna kurudia leads za jana


def test_run_writes_files(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "SEEN_FILE", tmp_path / "seen.json")
    monkeypatch.setattr(main, "LEADS_DIR", tmp_path / "leads")
    monkeypatch.setattr(main, "CSV_FILE", tmp_path / "leads" / "all_leads.csv")
    chosen = main.run(5, raw=sources.parse_reddit(REDDIT, "q"))
    assert len(chosen) == 2
    assert (tmp_path / "leads" / "all_leads.csv").read_text().count("\n") == 3
    assert main.run(5, raw=sources.parse_reddit(REDDIT, "q")) == []
