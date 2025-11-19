import os
import time
import json
import hashlib
import logging
from datetime import datetime, timezone
from typing import List, Dict, Iterable, Optional
import requests
import feedparser
from bs4 import BeautifulSoup
from urllib3.util import Retry
from requests.adapters import HTTPAdapter

"""
ethica_legal_idea_generation.py

Utilities to ingest news from multiple sources (RSS, NewsAPI, and simple article fetch)
and normalize them into a consistent internal format suitable for downstream functions.

Design goals:
- Normalize heterogeneous sources into a common dict schema
- Deduplicate by URL / content hash
- Cache/store ingested items to data/news.jsonl to avoid re-fetching
- Respect rate limits, use retries, and keep secrets out of code (use env vars)
- Keep dependencies minimal: requests, feedparser, beautifulsoup4 recommended
"""



# Optional third-party imports
try:
except Exception:
    feedparser = None

try:
except Exception:
    BeautifulSoup = None

# Configuration
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(DATA_DIR, exist_ok=True)
NEWS_CACHE_PATH = os.path.join(DATA_DIR, "news.jsonl")  # newline-delimited JSON for append/read
NEWSAPI_KEY = os.environ.get("NEWSAPI_KEY")  # set in environment if using NewsAPI.org
DEFAULT_HEADERS = {"User-Agent": "news-ingest/1.0 (+https://example.local)"}
REQUEST_TIMEOUT = 10  # seconds

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


# Common schema for normalized items
def _make_id(source: str, url: str, title: Optional[str]) -> str:
    base = f"{source}|{url}|{title or ''}"
    return hashlib.sha256(base.encode("utf-8")).hexdigest()


def _parse_datetime(dt_str: Optional[str]) -> Optional[str]:
    if not dt_str:
        return None
    # feedparser returns struct_time; requests/NewsAPI returns ISO strings
    try:
        # try parsing ISO formats first
        parsed = datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
        return parsed.astimezone(timezone.utc).isoformat()
    except Exception:
        try:
            import email.utils as eut

            t = eut.parsedate_to_datetime(dt_str)
            return t.astimezone(timezone.utc).isoformat()
        except Exception:
            return None


def normalize_item(raw: Dict) -> Dict:
    """
    Normalize heterogeneous item from RSS / NewsAPI / scraping into a consistent dict.
    Fields: id, source, url, title, summary, content, published_at (ISO UTC), authors, raw
    """
    source = raw.get("source", raw.get("source_name", "unknown"))
    url = raw.get("url") or raw.get("link") or raw.get("web_url")
    title = raw.get("title") or raw.get("headline") or ""
    summary = raw.get("summary") or raw.get("description") or raw.get("excerpt") or ""
    content = raw.get("content") or raw.get("article_text") or ""
    published_at = _parse_datetime(raw.get("published_at") or raw.get("published") or raw.get("pubDate"))
    authors = raw.get("authors") or raw.get("author") or []
    if isinstance(authors, str) and authors:
        authors = [authors]
    item_id = _make_id(source, url or "", title)
    return {
        "id": item_id,
        "source": source,
        "url": url,
        "title": title,
        "summary": summary,
        "content": content,
        "published_at": published_at,
        "authors": authors,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "raw": raw,
    }


# Simple HTTP session with retries
def _make_session() -> requests.Session:
    session = requests.Session()
    session.headers.update(DEFAULT_HEADERS)
    # requests Retry via urllib3
    try:

        retries = Retry(total=3, backoff_factor=1, status_forcelist=(429, 500, 502, 503, 504))
        adapter = HTTPAdapter(max_retries=retries)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
    except Exception:
        pass
    return session


# Fetch RSS feed
def fetch_rss(feed_url: str, source_name: Optional[str] = None) -> List[Dict]:
    if not feedparser:
        raise RuntimeError("feedparser is required for RSS support. Install feedparser.")
    logger.info("Fetching RSS: %s", feed_url)
    parsed = feedparser.parse(feed_url)
    items = []
    for entry in parsed.entries:
        raw = {
            "source": source_name or parsed.feed.get("title", feed_url),
            "title": entry.get("title"),
            "link": entry.get("link"),
            "summary": entry.get("summary"),
            "published": entry.get("published"),
            "authors": [a.get("name") for a in entry.get("authors", [])] if entry.get("authors") else entry.get("author"),
        }
        items.append(normalize_item(raw))
    return items


# Fetch NewsAPI.org (requires NEWSAPI_KEY env var)
def fetch_newsapi(query: str = "news", page_size: int = 20, max_pages: int = 2) -> List[Dict]:
    if not NEWSAPI_KEY:
        logger.warning("NEWSAPI_KEY not set; skipping NewsAPI fetch.")
        return []
    logger.info("Fetching NewsAPI for query: %s", query)
    session = _make_session()
    all_items = []
    base = "https://newsapi.org/v2/everything"
    for page in range(1, max_pages + 1):
        params = {"q": query, "pageSize": page_size, "page": page, "apiKey": NEWSAPI_KEY}
        resp = session.get(base, params=params, timeout=REQUEST_TIMEOUT)
        if resp.status_code != 200:
            logger.warning("NewsAPI returned status %s: %s", resp.status_code, resp.text[:200])
            break
        data = resp.json()
        for art in data.get("articles", []):
            raw = {
                "source": art.get("source", {}).get("name"),
                "title": art.get("title"),
                "url": art.get("url"),
                "description": art.get("description"),
                "content": art.get("content"),
                "published_at": art.get("publishedAt"),
                "author": art.get("author"),
            }
            all_items.append(normalize_item(raw))
        if page >= data.get("totalResults", 0) // page_size + 1:
            break
        time.sleep(1)  # be polite
    return all_items


# Very simple article fetch + text extraction
def fetch_article_text(url: str, max_chars: int = 20000) -> str:
    if not BeautifulSoup:
        raise RuntimeError("beautifulsoup4 is required for article fetching. Install beautifulsoup4.")
    session = _make_session()
    resp = session.get(url, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    # naive extraction: prefer <article>, fallback to largest <p> blob
    article_tag = soup.find("article")
    if article_tag:
        text = " ".join(p.get_text(separator=" ", strip=True) for p in article_tag.find_all("p"))
    else:
        ps = soup.find_all("p")
        text = " ".join(p.get_text(separator=" ", strip=True) for p in ps)
    return text[:max_chars]


# Persistence helpers
def load_seen_urls(path: str = NEWS_CACHE_PATH) -> set:
    seen = set()
    if not os.path.exists(path):
        return seen
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            try:
                obj = json.loads(line)
                if obj.get("url"):
                    seen.add(obj["url"])
            except Exception:
                continue
    return seen


def append_items(items: Iterable[Dict], path: str = NEWS_CACHE_PATH):
    if not items:
        return
    with open(path, "a", encoding="utf-8") as fh:
        for item in items:
            fh.write(json.dumps(item, ensure_ascii=False) + "\n")


# High-level ingestion orchestrator
def ingest(sources: Dict[str, Dict], limit_per_source: int = 20) -> List[Dict]:
    """
    sources: mapping name -> { "type": "rss"|"newsapi"|"manual", "url": "...", "query": "..."}
    Returns list of newly ingested normalized items (also appended to NEWS_CACHE_PATH).
    """
    seen_urls = load_seen_urls()
    new_items = []
    for name, cfg in sources.items():
        typ = cfg.get("type")
        try:
            if typ == "rss":
                feed_url = cfg["url"]
                items = fetch_rss(feed_url, source_name=name)[:limit_per_source]
            elif typ == "newsapi":
                query = cfg.get("query", name)
                items = fetch_newsapi(query, page_size=min(limit_per_source, 20), max_pages=1)
            elif typ == "manual":
                # manual is a pre-normalized list of dicts
                items = [normalize_item(dict(source=name, **x)) for x in cfg.get("items", [])]
            else:
                logger.warning("Unknown source type: %s", typ)
                items = []
        except Exception as e:
            logger.exception("Failed to fetch from %s: %s", name, e)
            items = []

        # Optional: fetch full article contents lazily for items missing content
        for it in items:
            url = it.get("url")
            if url and url not in seen_urls:
                if not it.get("content"):
                    try:
                        it["content"] = fetch_article_text(url)
                    except Exception:
                        # keep summary only if article fetch fails
                        pass

        # dedupe by URL
        to_add = []
        for it in items:
            url = it.get("url")
            if not url:
                # fallback to id dedupe
                if it["id"] in seen_urls:
                    continue
            if url and url in seen_urls:
                continue
            to_add.append(it)
            if url:
                seen_urls.add(url)
            else:
                seen_urls.add(it["id"])

        if to_add:
            append_items(to_add)
            new_items.extend(to_add)
        # politeness pause
        time.sleep(0.2)
    logger.info("Ingest complete: %d new items", len(new_items))
    return new_items


# Example usage helper
def default_sources():
    return {
        "Example RSS - BBC World": {"type": "rss", "url": "http://feeds.bbci.co.uk/news/world/rss.xml"},
        "Example RSS - Reuters": {"type": "rss", "url": "http://feeds.reuters.com/Reuters/worldNews"},
        "Search: technology (NewsAPI)": {"type": "newsapi", "query": "technology"},
    }


if __name__ == "__main__":
    # quick CLI demo: ingest default sources
    sources = default_sources()
    newly = ingest(sources)
    print(f"Ingested {len(newly)} new items. Cache at: {NEWS_CACHE_PATH}")