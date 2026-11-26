"""Vyanzo vya leads: Reddit (bure), DuckDuckGo (bure), Brave Search API (hiari, inahitaji key)."""
from __future__ import annotations

import os
import time
import urllib.parse
from dataclasses import dataclass, field
from datetime import datetime, timezone

import requests
from bs4 import BeautifulSoup

USER_AGENT = "YeraJourneyLeadBot/1.0 (lead research; contact via repo owner)"
TIMEOUT = 20


@dataclass
class RawLead:
    title: str
    url: str
    text: str
    source: str
    created: datetime | None = None
    author: str = ""
    query: str = ""
    extra: dict = field(default_factory=dict)


def _get(url: str, **kw) -> requests.Response | None:
    headers = {"User-Agent": USER_AGENT, **kw.pop("headers", {})}
    try:
        r = requests.get(url, headers=headers, timeout=TIMEOUT, **kw)
        r.raise_for_status()
        return r
    except requests.RequestException as e:
        print(f"  [onyo] {url[:80]}... imeshindwa: {e}")
        return None


# ---------------- Reddit ----------------
def parse_reddit(payload: dict, query: str) -> list[RawLead]:
    out = []
    for child in payload.get("data", {}).get("children", []):
        d = child.get("data", {})
        if d.get("over_18") or d.get("stickied"):
            continue
        out.append(RawLead(
            title=d.get("title", ""),
            url="https://www.reddit.com" + d.get("permalink", ""),
            text=d.get("selftext", "") or "",
            source=f"reddit/r/{d.get('subreddit', '')}",
            created=datetime.fromtimestamp(d.get("created_utc", 0), tz=timezone.utc),
            author=d.get("author", ""),
            query=query,
            extra={"comments": d.get("num_comments", 0)},
        ))
    return out


def search_reddit(query: str, subreddits: list[str] | None = None, limit: int = 25) -> list[RawLead]:
    params = {"q": query, "sort": "new", "t": "month", "limit": limit, "restrict_sr": "on"}
    if subreddits:
        url = f"https://www.reddit.com/r/{'+'.join(subreddits)}/search.json"
    else:
        url = "https://www.reddit.com/search.json"
        params.pop("restrict_sr")
    r = _get(url, params=params)
    time.sleep(2)  # heshimu rate limit ya Reddit
    if not r:
        return []
    try:
        return parse_reddit(r.json(), query)
    except ValueError:
        return []


# ---------------- DuckDuckGo (HTML) ----------------
def parse_duckduckgo(html: str, query: str) -> list[RawLead]:
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for res in soup.select("div.result"):
        a = res.select_one("a.result__a")
        if not a:
            continue
        href = a.get("href", "")
        # DDG hufunga link ndani ya redirect: //duckduckgo.com/l/?uddg=<url>
        if "uddg=" in href:
            href = urllib.parse.unquote(urllib.parse.parse_qs(urllib.parse.urlparse(href).query).get("uddg", [href])[0])
        snippet = res.select_one(".result__snippet")
        out.append(RawLead(
            title=a.get_text(" ", strip=True),
            url=href,
            text=snippet.get_text(" ", strip=True) if snippet else "",
            source="web/duckduckgo",
            query=query,
        ))
    return out


def search_duckduckgo(query: str) -> list[RawLead]:
    r = _get("https://html.duckduckgo.com/html/", params={"q": query, "df": "m"})
    time.sleep(3)
    return parse_duckduckgo(r.text, query) if r else []


# ---------------- Brave Search API (hiari) ----------------
def parse_brave(payload: dict, query: str) -> list[RawLead]:
    out = []
    for item in payload.get("web", {}).get("results", []):
        out.append(RawLead(
            title=item.get("title", ""),
            url=item.get("url", ""),
            text=BeautifulSoup(item.get("description", ""), "html.parser").get_text(" "),
            source="web/brave",
            query=query,
        ))
    return out


def search_brave(query: str) -> list[RawLead]:
    key = os.getenv("BRAVE_API_KEY")
    if not key:
        return []
    r = _get("https://api.search.brave.com/res/v1/web/search",
             params={"q": query, "freshness": "pm", "count": 20},
             headers={"X-Subscription-Token": key, "Accept": "application/json"})
    time.sleep(1)
    return parse_brave(r.json(), query) if r else []


def search_web(query: str) -> list[RawLead]:
    """Tumia Brave kama kuna key, vinginevyo DuckDuckGo."""
    return search_brave(query) if os.getenv("BRAVE_API_KEY") else search_duckduckgo(query)
