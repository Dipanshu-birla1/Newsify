
import requests
import streamlit as st


def search_fact_checks(query):
    if not query or not query.strip():
        return []

    url = "https://factchecktools.googleapis.com/v1alpha1/claims:search"

    params = {
        "query": query,
        "key": st.secrets["GOOGLE_FACT_CHECK_API"]
    }

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()

        data = response.json()
        claims = data.get("claims", [])

        results = []

        for claim in claims:
            reviews = claim.get("claimReview", [])

            for review in reviews:
                results.append({
                    "claim": claim.get("text"),
                    "publisher": review.get("publisher", {}).get("name"),
                    "rating": review.get("textualRating"),
                    "url": review.get("url"),
                    "title": review.get("title"),
                    "review_date": review.get("reviewDate")
                })

        return results

    except requests.RequestException as error:
        st.error("Google Fact Check lookup failed. Check the API configuration or try again later.")
        return None

    except ValueError as error:
        st.error("Google Fact Check returned an invalid response. Try again later.")
        return None
