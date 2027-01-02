
import requests
import streamlit as st
import re

def search_news(query):
    if not query or not query.strip():
        return []
    words = re.findall(r"[A-Za-z0-9]+", query)
    search_query = " ".join(words[:15])

    url = "https://gnews.io/api/v4/search"

    try:
        api_key = st.secrets["GNEWS_API_KEY"]
    except (KeyError, FileNotFoundError):
        return None
    params = {
    "q": search_query,
    "lang": "en",
    "max": 10,
    "apikey": api_key
}
    try:
        response = requests.get(url, params=params, timeout=15)

        if response.status_code != 200:
            return None

        data = response.json()
        articles = data.get("articles") if isinstance(data, dict) else None
        if not isinstance(articles, list):
            return None
        results = []

        for article in articles:
            if not isinstance(article, dict):
                return None
            source = article.get("source") or {}
            if not isinstance(source, dict):
                return None

            results.append({
                "title": article.get("title"),
                "description": article.get("description"),
                "url": article.get("url"),
                "source": source.get("name"),
                "published_at": article.get("publishedAt")
            })

        return results

    except (requests.RequestException, ValueError):
        return None
