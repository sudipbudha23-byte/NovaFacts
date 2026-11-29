#!/usr/bin/env python3
"""
NovaFacts RSS news updater.
Fetches trusted science/space/technology RSS feeds and merges new items into news.json.
Uses only Python standard-library modules.
"""
from __future__ import annotations

import datetime as dt
import email.utils
import html
import json
import re
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
NEWS_FILE = ROOT / "news.json"
MAX_ARTICLES = 120
USER_AGENT = "NovaFactsNewsBot/1.0 (+https://novafacts.pages.dev/)"

FEEDS = [
    ("NASA", "अन्तरिक्ष", "https://www.nasa.gov/feed/"),
    ("NASA Science", "विज्ञान", "https://science.nasa.gov/feed/"),
    ("ScienceDaily", "विज्ञान", "https://www.sciencedaily.com/rss/all.xml"),
    ("Phys.org", "विज्ञान", "https://phys.org/rss-feed/"),
    ("Phys.org Space", "अन्तरिक्ष", "https://phys.org/space-news/"),
    ("MIT News", "प्रविधि", "https://news.mit.edu/rss/feed"),
]

def clean(value: str) -> str:
    value = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", " ", value or "", flags=re.I)
    value = re.sub(r"<[^>]+>", " ", value)
    value = html.unescape(value)
    return re.sub(r"\s+", " ", value).strip()

def parse_date(value: str) -> str:
    if not value:
        return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    try:
        parsed = email.utils.parsedate_to_datetime(value)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed.astimezone(dt.timezone.utc).isoformat(timespec="seconds")
    except (TypeError, ValueError, OverflowError):
        return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

def fetch_feed(source: str, category: str, feed_url: str) -> list[dict]:
    request = urllib.request.Request(feed_url, headers={
        "User-Agent": USER_AGENT,
        "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml"
    })
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            raw = response.read(3_000_000)
        root = ET.fromstring(raw)
    except Exception as exc:
        print(f"[WARN] {source}: {exc}")
        return []

    entries = root.findall(".//item")
    if not entries:
        entries = root.findall(".//{http://www.w3.org/2005/Atom}entry")

    results = []
    for entry in entries[:30]:
        def get_text(*names: str) -> str:
            for name in names:
                node = entry.find(name)
                if node is not None and (node.text or "").strip():
                    return node.text.strip()
            return ""

        title = clean(get_text("title", "{http://www.w3.org/2005/Atom}title"))
        link = get_text("link")
        if not link:
            link_node = entry.find("{http://www.w3.org/2005/Atom}link")
            if link_node is not None:
                link = link_node.attrib.get("href", "")
        summary = clean(get_text("description", "summary", "content:encoded",
                                 "{http://www.w3.org/2005/Atom}summary",
                                 "{http://www.w3.org/2005/Atom}content"))
        published = get_text("pubDate", "published", "updated",
                             "{http://www.w3.org/2005/Atom}published",
                             "{http://www.w3.org/2005/Atom}updated")
        if not title or not link:
            continue
        parsed = urlparse(link)
        if parsed.scheme != "https" or not parsed.netloc:
            continue
        results.append({
            "title_ne": title,
            "summary_ne": summary[:900] or title,
            "url": link,
            "source": source,
            "category_ne": category,
            "published": parse_date(published)
        })
    return results

def load_existing() -> dict:
    if not NEWS_FILE.exists():
        return {"updated_at": "", "article_count": 0, "articles": []}
    try:
        data = json.loads(NEWS_FILE.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return {"updated_at": "", "article_count": len(data), "articles": data}
        if not isinstance(data.get("articles"), list):
            data["articles"] = []
        return data
    except (json.JSONDecodeError, OSError) as exc:
        raise RuntimeError(f"Could not safely read {NEWS_FILE}: {exc}") from exc

def main() -> None:
    existing = load_existing()
    old_articles = existing["articles"]
    by_url = {}
    for article in old_articles:
        if isinstance(article, dict) and article.get("url"):
            by_url[article["url"]] = article

    fetched = []
    for source, category, url in FEEDS:
        fetched.extend(fetch_feed(source, category, url))
        time.sleep(0.25)

    added = 0
    for article in fetched:
        key = article["url"]
        if key not in by_url:
            by_url[key] = article
            added += 1

    articles = list(by_url.values())
    articles.sort(key=lambda item: str(item.get("published", "")), reverse=True)
    articles = articles[:MAX_ARTICLES]

    output = {
        "updated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "article_count": len(articles),
        "articles": articles
    }
    NEWS_FILE.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"NovaFacts: fetched {len(fetched)} items; added {added}; saved {len(articles)} articles.")

if __name__ == "__main__":
    main()
