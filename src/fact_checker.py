import logging
import os

import requests
import streamlit as st

logger = logging.getLogger(__name__)

SECRET_KEYS = (
    "GOOGLE_FACT_CHECK_API",
    "GOOGLE_FACT_CHECK_API_KEY",
    "FACT_CHECK_API_KEY",
)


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


def search_fact_checks(query, language_code: str = "en"):
    if not query or not query.strip():
        return []

    api_key = _get_api_key()
    if not api_key:
        logger.warning("Google Fact Check API key is not configured.")
        return None

    url = "https://factchecktools.googleapis.com/v1alpha1/claims:search"
    params = {
        "query": query.strip(),
        "key": api_key,
        "languageCode": language_code,
    }

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()

        data = response.json()
        if not isinstance(data, dict):
            return None

        claims = data.get("claims", [])
        if not isinstance(claims, list):
            return None

        results = []
        seen = set()

        for claim in claims:
            if not isinstance(claim, dict):
                continue
            claim_text = claim.get("text")
            claim_lang = claim.get("languageCode")
            reviews = claim.get("claimReview", [])
            if not isinstance(reviews, list):
                continue

            for review in reviews:
                if not isinstance(review, dict):
                    continue
                review_url = review.get("url")
                dedupe_key = (
                    (review_url or "").strip().lower(),
                    (claim_text or "").strip().lower(),
                )
                if dedupe_key in seen:
                    continue
                seen.add(dedupe_key)

                publisher_obj = review.get("publisher")
                publisher_name = (
                    publisher_obj.get("name")
                    if isinstance(publisher_obj, dict)
                    else None
                )

                results.append(
                    {
                        "claim": claim_text,
                        "publisher": publisher_name,
                        "rating": review.get("textualRating"),
                        "url": review_url,
                        "title": review.get("title"),
                        "review_date": review.get("reviewDate"),
                        "language": review.get("languageCode") or claim_lang,
                    }
                )

        return results

    except (requests.RequestException, ValueError) as error:
        logger.warning("Google Fact Check lookup failed: %s", error)
        return None
