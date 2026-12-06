#!/usr/bin/env python3
"""NovaFacts RSS news updater with Nepali translation."""
from __future__ import annotations

import datetime as dt
import email.utils
import html
import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
NEWS_FILE = ROOT / "news.json"
MAX_ARTICLES = 120
USER_AGENT = "NovaFactsNewsBot/1.1 (+https://novafacts.pages.dev/)"
CATEGORY_NE = {
    "Space": "अन्तरिक्ष", "Science": "विज्ञान", "Earth": "पृथ्वी तथा वातावरण",
    "Biology": "जीवविज्ञान", "Technology": "प्रविधि", "AI": "कृत्रिम बुद्धिमत्ता",
    "Physics": "भौतिक विज्ञान", "Health": "स्वास्थ्य"
}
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
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", value))).strip()

def translate_ne(text: str) -> str:
    """Translate a short article field to Nepali using Google's public translate endpoint."""
    text = clean(text)
    if not text:
        return ""
    query = urllib.parse.urlencode({
        "client": "gtx", "sl": "auto", "tl": "ne", "dt": "t", "q": text[:4500]
    })
    request = urllib.request.Request(
        "https://translate.googleapis.com/translate_a/single?" + query,
        headers={"User-Agent": USER_AGENT}
    )
    with urllib.request.urlopen(request, timeout=25) as response:
        payload = json.loads(response.read().decode("utf-8"))
    translated = "".join(part[0] for part in payload[0] if part and part[0])
    return clean(translated)

def ensure_nepali(article: dict) -> bool:
    """Fill Nepali fields; return True only when Nepali translation is available."""
    title = article.get("title") or article.get("title_ne") or ""
    summary = article.get("summary") or article.get("summary_ne") or title
    if article.get("title_ne") and article.get("summary_ne"):
        return True
    try:
        combined = title + "\n\n" + summary[:3000]
        translated = translate_ne(combined)
        parts = translated.split("\n", 1)
        article["title_ne"] = parts[0].strip() or translate_ne(title)
        article["summary_ne"] = parts[1].strip() if len(parts) > 1 else translate_ne(summary[:3000])
        article["language"] = "ne"
        return bool(article["title_ne"] and article["summary_ne"])
    except Exception as exc:
        print(f"[WARN] Nepali translation failed for {title[:70]!r}: {exc}")
        article["title_ne"] = article.get("title_ne") or ""
        article["summary_ne"] = article.get("summary_ne") or ""
        article["language"] = "en"
        return False

def ai_enrich(article: dict) -> bool:
    """Optionally create a careful Nepali headline and summary when an API key is configured."""
    api_key = __import__("os").environ.get("NOVAFACTS_AI_API_KEY", "").strip()
    if not api_key:
        return False
    if article.get("ai_enriched"):
        return True
    source_title = clean(article.get("title", ""))
    source_summary = clean(article.get("summary", ""))[:2500]
    if not source_title or not source_summary:
        return False
    prompt = (
        "तलको विज्ञान समाचारको स्रोत सामग्री मात्र प्रयोग गरेर नेपालीमा छोटो, स्पष्ट शीर्षक "
        "र 2-3 वाक्यको सारांश बनाऊ। स्रोतमा नभएको तथ्य, मिति, संख्या वा निष्कर्ष नथप। "
        "अनिश्चित कुरा निश्चित रूपमा नलेख। JSON मात्र फर्काऊ: "
        '{"title_ne":"...","summary_ne":"..."}\\n\\n'
        f"मूल शीर्षक: {source_title}\\nमूल विवरण: {source_summary}"
    )
    payload = json.dumps({
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": "You are a cautious science-news editor. Never invent facts."},
            {"role": "user", "content": prompt}
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0.2
    }).encode("utf-8")
    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=payload,
        headers={"Authorization": "Bearer " + api_key,
                 "Content-Type": "application/json", "User-Agent": USER_AGENT},
        method="POST"
    )
    try:
        with urllib.request.urlopen(request, timeout=35) as response:
            result = json.loads(response.read().decode("utf-8"))
        content = result["choices"][0]["message"]["content"]
        generated = json.loads(content)
        title = clean(generated.get("title_ne", ""))
        summary = clean(generated.get("summary_ne", ""))
        if not title or not summary:
            return False
        article["title_ne"] = title[:240]
        article["summary_ne"] = summary[:1800]
        article["ai_enriched"] = True
        article["language"] = "ne"
        return True
    except Exception as exc:
        print(f"[WARN] AI enrichment failed for {source_title[:70]!r}: {exc}")
        return False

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
            root = ET.fromstring(response.read(3_000_000))
    except Exception as exc:
        print(f"[WARN] {source} RSS: {exc}")
        return []

    entries = root.findall(".//item") or root.findall(".//{http://www.w3.org/2005/Atom}entry")
    results = []
    for entry in entries[:25]:
        def get_text(*names: str) -> str:
            for name in names:
                node = entry.find(name)
                if node is not None and (node.text or "").strip():
                    return node.text.strip()
            return ""
        title = clean(get_text("title", "{http://www.w3.org/2005/Atom}title"))
        link = get_text("link")
        if not link:
            node = entry.find("{http://www.w3.org/2005/Atom}link")
            link = node.attrib.get("href", "") if node is not None else ""
        summary = clean(get_text("description", "summary", "{http://www.w3.org/2005/Atom}summary",
                                 "{http://www.w3.org/2005/Atom}content"))
        published = get_text("pubDate", "published", "updated",
                             "{http://www.w3.org/2005/Atom}published",
                             "{http://www.w3.org/2005/Atom}updated")
        parsed = urlparse(link)
        if not title or parsed.scheme != "https" or not parsed.netloc:
            continue
        results.append({
            "title": title, "summary": summary[:3000] or title, "url": link,
            "source": source, "category": category, "published": parse_date(published),
            "language": "en", "title_ne": "", "summary_ne": "",
            "category_ne": category
        })
    return results

def load_existing() -> dict:
    if not NEWS_FILE.exists():
        return {"articles": []}
    try:
        data = json.loads(NEWS_FILE.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return {"articles": data}
        if not isinstance(data.get("articles"), list):
            data["articles"] = []
        return data
    except (json.JSONDecodeError, OSError) as exc:
        raise RuntimeError(f"Cannot safely read news.json: {exc}") from exc

def main() -> None:
    data = load_existing()
    by_url = {
        article["url"]: article for article in data["articles"]
        if isinstance(article, dict) and article.get("url")
    }
    fetched = []
    for source, category, feed_url in FEEDS:
        fetched.extend(fetch_feed(source, category, feed_url))
        time.sleep(0.3)

    added = 0
    for article in fetched:
        if article["url"] not in by_url:
            by_url[article["url"]] = article
            added += 1

    articles = sorted(by_url.values(), key=lambda a: str(a.get("published", "")), reverse=True)[:MAX_ARTICLES]
    translated = 0
    for article in articles:
        original_category = article.get("category", "")
        article["category_ne"] = article.get("category_ne") or CATEGORY_NE.get(original_category, original_category or "समाचार")
        if ensure_nepali(article):
            translated += 1
        time.sleep(0.12)

    output = {
        "updated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "article_count": len(articles),
        "nepali_count": translated,
        "english_count": len(articles) - translated,
        "news_stats": {
            "total": len(articles),
            "nepali_articles": translated,
            "english_articles": len(articles) - translated,
            "nepali_titles": sum(bool(a.get("title_ne")) for a in articles),
            "nepali_summaries": sum(bool(a.get("summary_ne")) for a in articles)
        },
        "articles": articles,
        "note": "समाचार RSS स्रोतबाट स्वतः सङ्कलन हुन्छन्। नेपाली अनुवाद उपलब्ध नभए मूल भाषा सुरक्षित रहन्छ। NOVAFACTS_AI_API_KEY सेट भए AI ले स्रोतमा आधारित शीर्षक र सारांश सुधार गर्छ। प्रत्येक समाचारको मूल स्रोत लिङ्क सुरक्षित राखिन्छ।"
    }
    NEWS_FILE.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"NovaFacts: {len(articles)} articles; {added} new; {translated} translated to Nepali.")

if __name__ == "__main__":
    main()
