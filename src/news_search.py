import difflib
import logging
import os
import re
from urllib.parse import urlparse

import requests
import streamlit as st

logger = logging.getLogger(__name__)

SECRET_KEYS = ("GNEWS_API_KEY", "NEWS_API_KEY")


def _get_api_key() -> str | None:
    for key in SECRET_KEYS:
        env_val = os.getenv(key)
        if env_val:
            return env_val
        try:
            if key in st.secrets and st.secrets[key]:
                return str(st.secrets[key])
        except Exception:
            continue
    return None


def _normalize_title(title: str | None) -> str:
    if not title:
        return ""
    cleaned = re.split(r"\s+[-|]\s+", title.strip())[0]
    cleaned = re.sub(r"[^a-z0-9\s]", "", cleaned.lower())
    return re.sub(r"\s+", " ", cleaned).strip()


def _url_keys(raw_url: str | None) -> tuple[str, str]:
    if not raw_url:
        return "", ""
    parsed = urlparse(raw_url.strip())
    host = parsed.netloc.lower().removeprefix("www.")
    path = parsed.path.rstrip("/").lower()
    full_key = f"{host}{path}" if host and path else raw_url.strip().lower()
    segments = [seg for seg in path.split("/") if seg]
    slug = segments[-1] if segments else ""
    slug_key = slug if len(slug) >= 18 and slug.count("-") >= 2 else ""
    return full_key, slug_key


def deduplicate_articles(articles: list[dict]) -> list[dict]:
    """Remove syndicated duplicates by URL, long article slug, and similar titles."""
    unique: list[dict] = []
    seen_urls: set[str] = set()
    seen_slugs: set[str] = set()
    seen_titles: list[str] = []

    for article in articles:
        url_key, slug_key = _url_keys(article.get("url"))
        norm_title = _normalize_title(article.get("title"))

        if url_key and url_key in seen_urls:
            continue
        if slug_key and slug_key in seen_slugs:
            continue
        if norm_title:
            is_dup_title = any(
                norm_title == prev
                or (
                    len(norm_title) >= 20
                    and len(prev) >= 20
                    and difflib.SequenceMatcher(None, norm_title, prev).ratio() >= 0.85
                )
                for prev in seen_titles
            )
            if is_dup_title:
                continue

        if url_key:
            seen_urls.add(url_key)
        if slug_key:
            seen_slugs.add(slug_key)
        if norm_title:
            seen_titles.append(norm_title)
        unique.append(article)

    return unique


def search_news(query):
    if not query or not query.strip():
        return []

    words = re.findall(r"[A-Za-z0-9]+", query)
    search_query = " ".join(words[:15])
    if not search_query:
        return []

    api_key = _get_api_key()
    if not api_key:
        logger.warning("GNews API key is not configured.")
        return None

    url = "https://gnews.io/api/v4/search"
    params = {
        "q": search_query,
        "lang": "en",
        "max": 10,
        "apikey": api_key,
    }

    try:
        response = requests.get(url, params=params, timeout=15)
        if response.status_code != 200:
            logger.warning("GNews lookup returned HTTP %s.", response.status_code)
            return None

        data = response.json()
        articles = data.get("articles") if isinstance(data, dict) else None
        if not isinstance(articles, list):
            return None

        results = []
        for article in articles:
            if not isinstance(article, dict):
                continue
            source = article.get("source")
            source_name = source.get("name") if isinstance(source, dict) else None

            results.append(
                {
                    "title": article.get("title"),
                    "description": article.get("description"),
                    "url": article.get("url"),
                    "source": source_name,
                    "published_at": article.get("publishedAt"),
                }
            )

        return deduplicate_articles(results)

    except (requests.RequestException, ValueError) as error:
        logger.warning("GNews lookup failed: %s", error)
        return None
