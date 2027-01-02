import re

from src.fact_checker import search_fact_checks
from src.input_validator import validate_claim_input
from src.news_search import search_news
from src.predictor import get_vectorizer, predict_news

MIXED_PATTERNS = (
    r"\bhalf[\s-]true\b",
    r"\bpartly\s+(true|false)\b",
    r"\bpartially\s+(true|false)\b",
    r"\bmissing\s+context\b",
    r"\bout\s+of\s+context\b",
    r"\blacks?\s+context\b",
    r"\bneeds?\s+context\b",
    r"\bmisleading\b",
    r"\bmiscaptioned\b",
    r"\bmixed\b",
    r"\bdisputed\b",
    r"\bexaggerated\b",
    r"\bunproven\b",
    r"\bunverified\b",
    r"\binconclusive\b",
    r"\bunsupported\b",
    r"\baltered\s+context\b",
)

FALSE_PATTERNS = (
    r"\bnot\s+(true|accurate|real|confirmed|supported)\b",
    r"\bno\s+(evidence|proof|basis)\b",
    r"\bnever\s+happened\b",
    r"\bmostly\s+false\b",
    r"\bpants\s+on\s+fire\b",
    r"\bai[\s-]generated\b",
    r"\bartificial\s+intelligence\b",
    r"\bdeepfake\b",
    r"\bmanipulated\b",
    r"\baltered\b",
    r"\bfabricated\b",
    r"\bhoax\b",
    r"\bsatire\b",
    r"\bparody\b",
    r"\bscam\b",
    r"\bmisattributed\b",
    r"\bincorrect\b",
    r"\binaccurate\b",
    r"\buntrue\b",
    r"\bdebunked\b",
    r"\bfalse\b",
    r"\bfake\b",
    r"\bwrong\b",
    r"\bfalso\b",
    r"\bfalsa\b",
    r"\bengany",
)

TRUE_PATTERNS = (
    r"\bmostly\s+true\b",
    r"\btrue\b",
    r"\bcorrect\b",
    r"\baccurate\b",
    r"\bverified\b",
    r"\bconfirmed\b",
    r"\bauthentic\b",
    r"\bgenuine\b",
    r"\bverdadeiro\b",
    r"\bverdadero\b",
)


def normalize_fact_rating(rating: str | None) -> str:
    """Map free-text ClaimReview ratings into true, mixed, false, or unrated."""
    if not rating or not isinstance(rating, str):
        return "unrated"
    text = rating.strip().lower()
    if not text:
        return "unrated"

    if any(re.search(pattern, text) for pattern in MIXED_PATTERNS):
        return "mixed"
    if any(re.search(pattern, text) for pattern in FALSE_PATTERNS):
        return "false"
    if any(re.search(pattern, text) for pattern in TRUE_PATTERNS):
        return "true"
    return "unrated"


def compute_evidence_consensus(
    fact_checks: list[dict], fact_check_available: bool = True
) -> dict:
    """Aggregate normalized fact-check ratings into an evidence-first verdict."""
    true_count = 0
    false_count = 0
    mixed_count = 0
    unrated_count = 0

    for fact in fact_checks:
        bucket = fact.get("rating_bucket") or normalize_fact_rating(fact.get("rating"))
        fact["rating_bucket"] = bucket
        if bucket == "true":
            true_count += 1
        elif bucket == "false":
            false_count += 1
        elif bucket == "mixed":
            mixed_count += 1
        else:
            unrated_count += 1

    rated_total = true_count + false_count + mixed_count
    true_share = true_count / rated_total if rated_total else 0.0
    false_share = false_count / rated_total if rated_total else 0.0
    mixed_share = mixed_count / rated_total if rated_total else 0.0

    if not fact_check_available:
        verdict = "Lookup unavailable"
    elif rated_total == 0:
        verdict = "Unverified"
    elif true_count > 0 and false_count == 0 and true_share >= 0.6:
        verdict = "True"
    elif false_count > 0 and true_count == 0 and false_share >= 0.6:
        verdict = "False"
    elif true_share >= 0.7:
        verdict = "True"
    elif false_share >= 0.7:
        verdict = "False"
    else:
        verdict = "Mixed"

    return {
        "verdict": verdict,
        "true_count": true_count,
        "false_count": false_count,
        "mixed_count": mixed_count,
        "unrated_count": unrated_count,
        "rated_total": rated_total,
        "true_share": true_share,
        "false_share": false_share,
        "mixed_share": mixed_share,
    }


def verify_news(news_text):
    validation = validate_claim_input(news_text, get_vectorizer())
    if validation["status"] != "valid":
        raise ValueError(validation["reason"])

    cleaned_text = validation["cleaned"]
    ml_result = predict_news(cleaned_text)
    news_results = search_news(cleaned_text)
    fact_results = search_fact_checks(cleaned_text)

    fact_check_available = fact_results is not None
    normalized_facts = [dict(item) for item in (fact_results or [])]
    consensus = compute_evidence_consensus(
        normalized_facts, fact_check_available=fact_check_available
    )

    return {
        "ml_prediction": ml_result,
        "news_articles": news_results or [],
        "news_available": news_results is not None,
        "fact_checks": normalized_facts,
        "fact_check_available": fact_check_available,
        "verdict": consensus["verdict"],
        "evidence_consensus": consensus,
        "input_validation": validation,
        "evidence_status": (
            "Fact-check lookup unavailable"
            if fact_results is None
            else "Existing fact-checks found"
            if fact_results
            else "Related news articles found"
            if news_results
            else "News lookup unavailable"
            if news_results is None
            else "Insufficient evidence"
        ),
    }
