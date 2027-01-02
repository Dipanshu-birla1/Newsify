import html
import logging
import os
import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import streamlit as st
from src.verifier import verify_news

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("newsify")

BASE_DIR = Path(__file__).resolve().parent
CSS_PATH = BASE_DIR / "assets" / "styles.css"
MODEL_PATH = BASE_DIR / "models" / "newsify_model.joblib"
IST = ZoneInfo("Asia/Kolkata")

st.set_page_config(
    page_title="Newsify",
    layout="wide",
    initial_sidebar_state="expanded",
)


def load_css() -> None:
    if CSS_PATH.exists():
        st.markdown(
            f"<style>{CSS_PATH.read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True,
        )


def init_state() -> None:
    defaults = {
        "history": [],
        "last_result": None,
        "page_navigation": "Overview",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def safe(value: object) -> str:
    return html.escape("" if value is None else str(value))


def now_ist() -> str:
    return datetime.now(IST).strftime("%d %b %Y, %I:%M %p IST")


def validate_claim(text: str) -> str:
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("Enter a headline or article before running analysis.")
    words = re.findall(r"[A-Za-z]{2,}", cleaned)
    if len(cleaned) < 20 or len(words) < 4:
        raise ValueError(
            "Please enter a complete headline or claim (at least 20 characters and 4 words)."
        )
    return cleaned


def has_secret(keys: tuple[str, ...]) -> bool:
    for key in keys:
        if os.getenv(key):
            return True
        try:
            if key in st.secrets and st.secrets[key]:
                return True
        except Exception:
            pass
    return False


def get_system_health() -> dict[str, tuple[bool, str]]:
    return {
        "ML Model": (MODEL_PATH.exists(), "Loaded" if MODEL_PATH.exists() else "Missing"),
        "GNews API": (
            has_secret(("GNEWS_API_KEY", "NEWS_API_KEY")),
            "Configured" if has_secret(("GNEWS_API_KEY", "NEWS_API_KEY")) else "Missing",
        ),
        "Fact Check API": (
            has_secret(("GOOGLE_FACT_CHECK_API", "GOOGLE_FACT_CHECK_API_KEY", "FACT_CHECK_API_KEY")),
            "Configured"
            if has_secret(("GOOGLE_FACT_CHECK_API", "GOOGLE_FACT_CHECK_API_KEY", "FACT_CHECK_API_KEY"))
            else "Missing",
        ),
    }


def extract_probabilities(ml: dict) -> tuple[float, float]:
    confidence = float(ml.get("confidence", 0.0))
    real_prob = confidence if ml.get("prediction") == 1 else 1.0 - confidence
    return real_prob, 1.0 - real_prob


def short_status(status: str) -> str:
    mapping = {
        "Insufficient evidence": "Low evidence",
    }
    return mapping.get(status, status)


@st.cache_data(ttl=1800, show_spinner=False)
def run_verification(text: str) -> dict:
    return verify_news(text.strip())


def render_header(title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="page-heading">{safe(title)}</div>
        <div class="page-lead">{safe(subtitle)}</div>
        """,
        unsafe_allow_html=True,
    )


def render_stat_card(label: str, value: object, note: str) -> None:
    st.markdown(
        f"""
        <div class="card">
            <div class="card-label">{safe(label)}</div>
            <div class="card-value">{safe(value)}</div>
            <div class="card-note">{safe(note)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_fact_checks(facts: list[dict]) -> None:
    st.subheader("Fact-Check Records")
    if not facts:
        st.caption("No matching fact-check records were returned for this claim.")
        return

    for fact in facts:
        publisher = safe(fact.get("publisher") or "Unknown publisher")
        claim = safe(fact.get("claim"))
        rating = safe(fact.get("rating") or "Unrated")
        title = safe(fact.get("title") or fact.get("claim"))
        review_date = safe(fact.get("review_date") or "Date unavailable")
        url = html.escape(str(fact.get("url") or ""), quote=True)
        link_html = (
            f'<a class="ext-link" href="{url}" target="_blank" rel="noopener noreferrer">Source</a>'
            if url
            else ""
        )

        st.markdown(
            f"""
            <div class="evidence-card">
                <div class="evidence-title">{title}</div>
                <div class="evidence-body">{claim}</div>
                <div class="evidence-meta">
                    <span class="tag">{publisher}</span>
                    <span class="tag tag-warn">Rating: {rating}</span>
                    <span>{review_date}</span>
                    {link_html}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_news_articles(articles: list[dict]) -> None:
    st.subheader("Related Coverage")
    if not articles:
        st.caption("No related news articles were found.")
        return

    for article in articles:
        title = safe(article.get("title"))
        description = safe(article.get("description"))
        source = safe(article.get("source") or "Unknown source")
        published = safe(article.get("published_at") or "")
        url = html.escape(str(article.get("url") or ""), quote=True)
        link_html = (
            f'<a class="ext-link" href="{url}" target="_blank" rel="noopener noreferrer">Read article</a>'
            if url
            else ""
        )

        st.markdown(
            f"""
            <div class="evidence-card">
                <div class="evidence-title">{title}</div>
                <div class="evidence-body">{description}</div>
                <div class="evidence-meta">
                    <span class="tag">{source}</span>
                    <span>{published}</span>
                    {link_html}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_sidebar() -> str:
    with st.sidebar:
        st.markdown(
            """
            <div class="brand-mark">Newsify</div>
            <div class="brand-sub">Claim verification desk</div>
            <div class="nav-label">Workspace</div>
            """,
            unsafe_allow_html=True,
        )

        page = st.radio(
            "Navigation",
            ["Overview", "Verify Claim", "History", "System"],
            key="page_navigation",
            label_visibility="collapsed",
        )

        st.markdown('<div class="nav-label">Runtime Status</div>', unsafe_allow_html=True)
        for service, (ok, label) in get_system_health().items():
            status_class = "dot-ok" if ok else "dot-err"
            st.markdown(
                f"""
                <div class="status-row">
                    <span>{safe(service)}</span>
                    <span class="{status_class}">{safe(label)}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.divider()
        st.caption("Newsify v1.1")
    return page


def render_overview() -> None:
    render_header(
        "Overview",
        "Session metrics and recent claim evaluations.",
    )

    history = st.session_state.history
    total = len(history)
    real_count = sum(1 for item in history if item["prediction"] == "Real News")
    fake_count = sum(1 for item in history if item["prediction"] == "Fake News")
    inconclusive = sum(1 for item in history if item["status"] == "Insufficient evidence")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_stat_card("Total Checked", total, "Current session")
    with c2:
        render_stat_card("Real Predictions", real_count, "Classifier output")
    with c3:
        render_stat_card("Fake Predictions", fake_count, "Classifier output")
    with c4:
        render_stat_card("Inconclusive", inconclusive, "Low external evidence")

    left, right = st.columns([1.4, 1], gap="large")

    with left:
        with st.container(border=True):
            st.markdown("#### Run a new verification")
            st.caption(
                "Evaluate a headline or article against the trained TF-IDF classifier, "
                "live news coverage, and published fact-checks."
            )
            st.button(
                "Open Verification Desk",
                type="primary",
                use_container_width=True,
                on_click=lambda: st.session_state.update(page_navigation="Verify Claim"),
            )

        with st.container(border=True):
            st.markdown("#### Pipeline")
            st.markdown(
                "1. **Text Classification** — Scores linguistic patterns using TF-IDF and Logistic Regression.\n"
                "2. **News Retrieval** — Queries GNews for corroborating coverage.\n"
                "3. **Fact-Check Lookup** — Checks Google Fact Check Tools for prior reviews."
            )

    with right:
        with st.container(border=True):
            st.markdown("#### Recent Activity")
            if not history:
                st.caption("No claims checked in this session yet.")
            else:
                for item in reversed(history[-5:]):
                    tag_class = "tag-real" if item["prediction"] == "Real News" else "tag-fake"
                    st.markdown(
                        f"""
                        <div class="evidence-card">
                            <div class="evidence-title">{safe(item["claim"][:85])}</div>
                            <div class="evidence-meta">
                                <span class="tag {tag_class}">{safe(item["prediction"])}</span>
                                <span>{safe(item["time"])}</span>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )


def render_verify() -> None:
    render_header(
        "Verify Claim",
        "Paste a headline, claim, or full article to inspect classifier scores and external sources.",
    )

    with st.form("verify_form", clear_on_submit=False):
        news_text = st.text_area(
            "Claim or article text",
            height=190,
            placeholder="Paste a headline or news excerpt (at least 4 words)...",
        )
        submitted = st.form_submit_button("Run Analysis", type="primary", use_container_width=True)

    if submitted:
        st.session_state.last_result = None
        try:
            cleaned = validate_claim(news_text)
            with st.spinner("Running classifier and querying external sources..."):
                result = run_verification(cleaned)

            ml = result["ml_prediction"]
            real_prob, fake_prob = extract_probabilities(ml)
            st.session_state.last_result = result
            st.session_state.history.append(
                {
                    "claim": cleaned,
                    "prediction": ml["label"].replace(" News", " news pattern"),
                    "confidence": float(ml.get("confidence", 0.0)),
                    "real_prob": real_prob,
                    "fake_prob": fake_prob,
                    "status": result["evidence_status"],
                    "fact_count": len(result["fact_checks"]) if result.get("fact_check_available", True) else "Unavailable",
                    "news_count": len(result["news_articles"]) if result.get("news_available", True) else "Unavailable",
                    "time": now_ist(),
                }
            )
        except ValueError as err:
            st.warning(str(err))
        except Exception:
            logger.exception("Verification pipeline failed.")
            st.error(
                "Verification failed due to a server or API configuration error. "
                "Please check your Streamlit Secrets and server logs."
            )

    result = st.session_state.last_result
    if result is None:
        return

    ml = result["ml_prediction"]
    prediction = ml["label"].replace(" News", "-news pattern")
    confidence = float(ml["confidence"])
    real_prob, fake_prob = extract_probabilities(ml)
    fact_check_available = result.get("fact_check_available", True)
    fact_check_count = len(result["fact_checks"]) if fact_check_available else "Unavailable"
    status = "Lookup unavailable" if not fact_check_available else short_status(result["evidence_status"])
    news_available = result.get("news_available", True)
    news_count = len(result["news_articles"]) if news_available else "Unavailable"

    st.divider()
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_stat_card("Model Pattern", prediction, f"Model score: {confidence:.1%}")
    with col2:
        render_stat_card("Evidence Status", status, "External lookup")
    with col3:
        render_stat_card("Fact-Checks", fact_check_count, "Matching records" if fact_check_available else "Lookup failed")
    with col4:
        render_stat_card("News Articles", news_count, "Related coverage" if news_available else "Lookup failed")

    with st.container(border=True):
        st.markdown("#### Class Probability Split")
        st.markdown(
            f"""
            <div class="prob-header">
                <span>Real · {real_prob:.1%}</span>
                <span>Fake · {fake_prob:.1%}</span>
            </div>
            <div class="prob-track">
                <div class="prob-real" style="width:{real_prob * 100:.2f}%"></div>
                <div class="prob-fake" style="width:{fake_prob * 100:.2f}%"></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption(
            "Model probabilities reflect text patterns from training data, not verified factual truth. "
            "Short headlines often yield overconfident scores."
        )

    tab_facts, tab_news = st.tabs(
        [
            f"Fact Checks ({fact_check_count})",
            f"News Coverage ({news_count})",
        ]
    )
    with tab_facts:
        if fact_check_available:
            render_fact_checks(result["fact_checks"])
        else:
            st.warning("Fact-check lookup failed. Results are unavailable.")
    with tab_news:
        if news_available:
            render_news_articles(result["news_articles"])
        else:
            st.warning("News lookup failed. Results are unavailable.")


def render_history() -> None:
    render_header("History", "Claims evaluated during the current session.")

    if not st.session_state.history:
        st.caption("No verification history yet.")
        return

    for idx, item in enumerate(reversed(st.session_state.history), 1):
        with st.expander(f"{idx}. {item['claim'][:95]}"):
            c1, c2, c3 = st.columns(3)
            c1.metric("Model pattern", item["prediction"])
            c2.metric("Model score", f"{item.get('confidence', 0.0):.1%}")
            c3.metric("Evidence", short_status(item["status"]))
            st.caption(
                f"Real: {item.get('real_prob', 0.0):.1%} · Fake: {item.get('fake_prob', 0.0):.1%} · "
                f"Fact-checks: {item.get('fact_count', 0)} · News: {item.get('news_count', 0)} · "
                f"{item['time']}"
            )

    if st.button("Clear Session History"):
        st.session_state.history = []
        st.session_state.last_result = None
        st.rerun()


def render_system() -> None:
    render_header("System", "Architecture and component overview.")

    c1, c2, c3 = st.columns(3)
    with c1:
        render_stat_card("Classifier", "Scikit-learn", "TF-IDF + Logistic Regression")
    with c2:
        render_stat_card("News Retrieval", "GNews API", "Live headline search")
    with c3:
        render_stat_card("Fact Checking", "Google API", "ClaimReview database")

    with st.container(border=True):
        st.markdown("#### Scope & Limitations")
        st.write(
            "Newsify aggregates statistical text classification with external news and "
            "fact-check lookups to assist manual review. Always inspect the linked primary sources."
        )


def main() -> None:
    load_css()
    init_state()
    st.markdown('<div class="masthead"><span>Newsify</span><span>Claim verification desk</span></div>', unsafe_allow_html=True)
    render_verify()
    st.caption("The classifier is a signal, not proof. Inspect the linked sources before drawing a conclusion.")

if __name__ == "__main__":
    main()
