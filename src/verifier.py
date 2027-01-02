
from src.predictor import predict_news
from src.news_search import search_news
from src.fact_checker import search_fact_checks


def verify_news(news_text):

    if not isinstance(news_text, str) or not news_text.strip():
        raise ValueError("Please provide a news claim or article.")

    ml_result = predict_news(news_text)

    news_results = search_news(news_text)

    fact_results = search_fact_checks(news_text)

    return {
        "ml_prediction": ml_result,
        "news_articles": news_results or [],
        "news_available": news_results is not None,
        "fact_checks": fact_results or [],
        "fact_check_available": fact_results is not None,
        "evidence_status": (
            "Fact-check lookup unavailable" if fact_results is None else "Existing fact-checks found"
            if fact_results
            else "Related news articles found"
            if news_results
            else "News lookup unavailable" if news_results is None else "Insufficient evidence"
        )
    }
