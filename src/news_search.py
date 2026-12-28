
import requests
import streamlit as st
import re

def search_news(query):
    if not query or not query.strip():
        return []
    words = re.findall(r"[A-Za-z0-9]+", query)
    search_query = " ".join(words[:15])

    url = "https://gnews.io/api/v4/search"

    params = {
    "q": search_query,
    "lang": "en",
    "max": 10,
    "apikey": st.secrets["GNEWS_API_KEY"]
}
    try:
        response = requests.get(url, params=params, timeout=15)

        if response.status_code != 200:
            try:
                error_data = response.json()
                message = error_data.get("errors", ["Unknown API error"])
            except ValueError:
                message = "Unable to read API error response"

            st.error(f"GNews API error ({response.status_code}): {message}")
            return []

        data = response.json()
        articles = data.get("articles", [])
        results = []

        for article in articles:
            source = article.get("source") or {}

            results.append({
                "title": article.get("title"),
                "description": article.get("description"),
                "url": article.get("url"),
                "source": source.get("name"),
                "published_at": article.get("publishedAt")
            })

        return results

    except requests.RequestException:
        st.error("Unable to connect to GNews. Please try again.")
        return []
