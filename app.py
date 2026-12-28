
import streamlit as st
import html
from datetime import datetime
from src.verifier import verify_news


st.set_page_config(
    page_title="Newsify | News Intelligence",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded"
)

if "history" not in st.session_state:
    st.session_state.history = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None

if "page_navigation" not in st.session_state:
    st.session_state.page_navigation = "Dashboard"


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Force readable text throughout the application */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMarkdownContainer"],
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] p,
label,
h1, h2, h3, h4,
p, span, li {
    color: #172033 !important;
}

/* Input fields */
.stTextArea textarea,
.stTextInput input {
    background-color: #FFFFFF !important;
    color: #172033 !important;
    border: 1px solid #DCE3ED !important;
    caret-color: #172033 !important;
}

.stTextArea textarea::placeholder,
.stTextInput input::placeholder {
    color: #8993A5 !important;
    opacity: 1 !important;
}

/* Input labels */
[data-testid="stWidgetLabel"] p {
    color: #172033 !important;
    font-weight: 600 !important;
}

/* Primary buttons */
.stButton > button,
.stFormSubmitButton > button,
button[kind="primary"] {
    background: #2563EB !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #174FC0 !important;
    color: #FFFFFF !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #FFFFFF !important;
}

[data-testid="stSidebar"] * {
    color: #172033 !important;
}

/* Secondary text */
.muted,
.metric-label,
.metric-note,
.panel-subtitle,
.result-description {
    color: #778195 !important;
}

.stApp {
    background: #F4F6FA;
    color: #172033;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding: 2rem 2.5rem 3rem 2.5rem;
    max-width: 1600px;
}

[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid #E9EDF3;
}

[data-testid="stSidebar"] .block-container {
    padding: 2rem 1rem;
}

.brand {
    font-size: 25px;
    font-weight: 800;
    color: #172033;
    letter-spacing: -1px;
    margin-bottom: 5px;
}

.brand span {
    color: #2563EB;
}

.muted {
    color: #8993A5;
    font-size: 12px;
}

.section-label {
    font-size: 11px;
    font-weight: 700;
    color: #9AA3B2;
    letter-spacing: 1.2px;
    margin: 20px 0 10px 0;
}

.page-title {
    font-size: 29px;
    font-weight: 800;
    color: #172033;
    letter-spacing: -1px;
    margin-bottom: 4px;
}

.page-subtitle {
    color: #8993A5;
    font-size: 13px;
    margin-bottom: 24px;
}

.metric-card {
    background: #FFFFFF;
    border: 1px solid #E9EDF3;
    border-radius: 15px;
    padding: 19px;
    min-height: 120px;
    box-shadow: 0 3px 12px rgba(20, 35, 70, 0.025);
}

.metric-label {
    color: #8993A5;
    font-size: 12px;
    font-weight: 500;
}

.metric-value {
    color: #172033;
    font-size: 27px;
    font-weight: 800;
    margin-top: 9px;
}

.metric-note {
    color: #8993A5;
    font-size: 11px;
    margin-top: 5px;
}

.panel {
    background: #FFFFFF;
    border: 1px solid #E9EDF3;
    border-radius: 15px;
    padding: 21px;
    margin-bottom: 18px;
    box-shadow: 0 3px 12px rgba(20, 35, 70, 0.025);
}

.panel-title {
    font-size: 15px;
    font-weight: 700;
    color: #172033;
    margin-bottom: 5px;
}

.panel-subtitle {
    font-size: 11px;
    color: #8993A5;
    margin-bottom: 17px;
}

.result-card {
    background: #FFFFFF;
    border: 1px solid #E9EDF3;
    border-radius: 15px;
    padding: 22px;
    margin: 12px 0;
}

.result-title {
    font-size: 14px;
    font-weight: 700;
    color: #172033;
    margin-bottom: 7px;
}

.result-description {
    font-size: 12px;
    line-height: 1.7;
    color: #778195;
}

.source-tag {
    display: inline-block;
    background: #EEF4FF;
    color: #2563EB;
    padding: 5px 9px;
    border-radius: 6px;
    font-size: 10px;
    font-weight: 700;
    margin: 5px 0;
}

.status {
    display: inline-block;
    padding: 7px 12px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 700;
}

.status-green {
    background: #E8F8EF;
    color: #16834A;
}

.status-yellow {
    background: #FFF5DF;
    color: #A66B00;
}

.status-red {
    background: #FDECEC;
    color: #C33A3A;
}

.status-blue {
    background: #EAF1FF;
    color: #2563EB;
}

.probability-track {
    height: 11px;
    width: 100%;
    display: flex;
    overflow: hidden;
    border-radius: 20px;
    background: #EDF0F5;
    margin: 12px 0;
}

.real-bar {
    height: 100%;
    background: #2878E8;
}

.fake-bar {
    height: 100%;
    background: #F1A44B;
}

.probability-label {
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    color: #697589;
    margin-top: 12px;
}

.article-link {
    color: #2563EB;
    font-size: 12px;
    font-weight: 600;
    text-decoration: none;
}

.empty-state {
    text-align: center;
    padding: 35px 15px;
    color: #8993A5;
    font-size: 12px;
}

div.stButton > button {
    background: #2563EB;
    color: white;
    border: none;
    border-radius: 9px;
    padding: 10px 20px;
    font-weight: 600;
    transition: 0.2s;
}

div.stButton > button:hover {
    background: #174FC0;
    color: white;
    border: none;
}

div[data-testid="stTextArea"] textarea {
    background: #FFFFFF !important;
    color: #172033 !important;
    border: 1px solid #E2E7EF !important;
    border-radius: 10px;
    font-size: 13px;
}

div[data-testid="stTextArea"] textarea::placeholder {
    color: #8993A5 !important;
    opacity: 1 !important;
}

hr {
    border-color: #E9EDF3;
}

footer {
    visibility: hidden;
}

.stFormSubmitButton > button p,
.stButton > button p {
    color: #FFFFFF !important;
    font-weight: 600 !important;
}
</style>
""", unsafe_allow_html=True)


def safe(value):
    return html.escape(str(value or ""))


def metric_card(label, value, note):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{safe(label)}</div>
        <div class="metric-value">{safe(value)}</div>
        <div class="metric-note">{safe(note)}</div>
    </div>
    """, unsafe_allow_html=True)


def show_page_header(title, subtitle):
    st.markdown(f"""
    <div class="page-title">{safe(title)}</div>
    <div class="page-subtitle">{safe(subtitle)}</div>
    """, unsafe_allow_html=True)


def show_fact_checks(facts):
    st.markdown("### Existing fact-checks")

    if not facts:
        st.info("No matching existing fact-checks were found.")
        return

    for fact in facts:
        publisher = safe(fact.get("publisher"))
        claim = safe(fact.get("claim"))
        rating = safe(fact.get("rating"))
        title = safe(fact.get("title"))
        url = html.escape(
            str(fact.get("url") or ""),
            quote=True
        )
        review_date = safe(fact.get("review_date"))

        st.markdown(f"""
        <div class="result-card">
            <div class="result-title">{title or claim}</div>
            <div class="result-description">{claim}</div>
            <span class="source-tag">{publisher}</span>
            <p><b>Publisher rating:</b> {rating or "Not specified"}</p>
            <div class="result-description">Review date: {review_date or "Not available"}</div>
            <a class="article-link" href="{url}" target="_blank">
                Read original fact-check ↗
            </a>
        </div>
        """, unsafe_allow_html=True)


def show_news_articles(articles):
    st.markdown("### Related news coverage")

    if not articles:
        st.info("No related news articles were found.")
        return

    for article in articles:
        title = safe(article.get("title"))
        description = safe(article.get("description"))
        source = safe(article.get("source"))
        published = safe(article.get("published_at"))
        url = html.escape(
            str(article.get("url") or ""),
            quote=True
        )

        st.markdown(f"""
        <div class="result-card">
            <div class="result-title">{title}</div>
            <div class="result-description">{description}</div>
            <span class="source-tag">{source}</span>
            <div class="result-description">{published}</div>
            <a class="article-link" href="{url}" target="_blank">
                Read full article ↗
            </a>
        </div>
        """, unsafe_allow_html=True)


with st.sidebar:
    st.markdown("""
    <div class="brand">News<span>ify.</span></div>
    <div class="muted">AI-powered news intelligence</div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-label">WORKSPACE</div>',
                unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Verify News",
            "Verification History",
            "About Newsify"
        ],
        key="page_navigation",
        label_visibility="collapsed"
    )

    st.markdown("---")

    st.markdown('<div class="section-label">SYSTEM</div>',
                unsafe_allow_html=True)

    st.markdown("""
    <div class="muted">
        <span style="color:#16A34A;">●</span>
        ML Model: Loaded<br><br>
        <span style="color:#16A34A;">●</span>
        News Search: Connected<br><br>
        <span style="color:#16A34A;">●</span>
        Fact Check: Connected
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.caption("Newsify · Development Version")


if page == "Dashboard":

    show_page_header(
        "Dashboard",
        "Welcome to Newsify. Monitor news verification and evidence."
    )

    total = len(st.session_state.history)
    fake_count = sum(
        1 for item in st.session_state.history
        if item["prediction"] == "Fake News"
    )
    real_count = sum(
        1 for item in st.session_state.history
        if item["prediction"] == "Real News"
    )

    inconclusive_count = sum(
        1 for item in st.session_state.history
        if item["status"] == "Insufficient evidence"
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("Total Analyses", total, "Analyses in this session")

    with c2:
        metric_card("Real News Predictions", real_count, "ML model predictions")

    with c3:
        metric_card("Fake News Predictions", fake_count, "ML model predictions")

    with c4:
        metric_card("Inconclusive", inconclusive_count, "Insufficient evidence")

    st.write("")

    left, right = st.columns([1.5, 1])

    with left:
        st.markdown("""
        <div class="panel">
            <div class="panel-title">Start a verification</div>
            <div class="panel-subtitle">
                Analyze a headline, claim or news article using AI and external evidence.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Start News Verification", use_container_width=True):
            st.session_state.page_navigation = "Verify News"
            st.rerun()

        st.markdown("""
        <div class="panel">
            <div class="panel-title">How Newsify works</div>
            <div class="panel-subtitle">Three independent analysis components</div>
            <p><b>01 · Machine Learning</b><br>
            <span class="muted">Classifies text using the trained ML model.</span></p>
            <p><b>02 · News Search</b><br>
            <span class="muted">Finds related news coverage using GNews.</span></p>
            <p><b>03 · Fact Checking</b><br>
            <span class="muted">Searches previously reviewed claims using Google's Fact Check API.</span></p>
        </div>
        """, unsafe_allow_html=True)

    with right:
        st.markdown("""
        <div class="panel">
            <div class="panel-title">Recent activity</div>
            <div class="panel-subtitle">Your latest verification requests</div>
        </div>
        """, unsafe_allow_html=True)

        if not st.session_state.history:
            st.markdown("""
            <div class="empty-state">
                No activity yet.<br>
                Your verification history will appear here.
            </div>
            """, unsafe_allow_html=True)
        else:
            for item in reversed(st.session_state.history[-5:]):
                st.markdown(f"""
                <div class="result-card">
                    <div class="result-title">{safe(item["claim"][:90])}</div>
                    <div class="result-description">
                        {safe(item["prediction"])} · {safe(item["time"])}
                    </div>
                </div>
                """, unsafe_allow_html=True)


elif page == "Verify News":

    show_page_header(
        "News Verification",
        "Submit a news claim or article to analyze its credibility."
    )

    st.markdown("""
    <div class="panel">
        <div class="panel-title">Analyze your news</div>
        <div class="panel-subtitle">
            Enter a headline, statement or complete article.
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.form("news_form"):
        news_text = st.text_area(
            "News content",
            height=220,
            placeholder="Example: India won the 2024 T20 Cricket World Cup..."
        )

        submitted = st.form_submit_button(
            "Analyze News",
            use_container_width=True
        )

    if submitted:
        # Clear the previous report so an empty/failed submission cannot show stale results.
        st.session_state.last_result = None

        if not news_text or not news_text.strip():
            st.warning("Please enter a news claim or article.")

        else:
            try:
                with st.spinner("Analyzing news and collecting evidence..."):
                    result = verify_news(news_text)

                st.session_state.last_result = result

                ml = result["ml_prediction"]
                confidence = ml["confidence"]
                prediction = ml["label"]

                real_probability = (
                    confidence if ml["prediction"] == 1
                    else 1 - confidence
                )
                fake_probability = 1 - real_probability

                status = result["evidence_status"]

                st.session_state.history.append({
                    "claim": news_text,
                    "prediction": prediction,
                    "status": status,
                    "time": datetime.now().strftime("%d %b %Y, %I:%M %p")
                })

            except ValueError as error:
                st.warning(str(error))
                result = None

            except Exception:
                # Keep API keys and request URLs out of user-facing error messages.
                st.error("Analysis failed. Check your API configuration and terminal logs for details.")
                result = None

    result = st.session_state.last_result

    if result is not None:

        ml = result["ml_prediction"]
        confidence = ml["confidence"]
        prediction = ml["label"]

        real_probability = (
            confidence if ml["prediction"] == 1
            else 1 - confidence
        )
        fake_probability = 1 - real_probability

        status = result["evidence_status"]

        st.divider()
        st.markdown("## Analysis Report")

        top1, top2 = st.columns([1, 1])

        with top1:
            st.markdown("""
            <div class="panel">
                <div class="panel-title">ML Prediction</div>
                <div class="panel-subtitle">
                    Classification from the trained machine learning model
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.metric("Predicted class", prediction)
            st.metric("Model confidence", f"{confidence:.2%}")

        with top2:
            st.markdown("""
            <div class="panel">
                <div class="panel-title">Evidence Assessment</div>
                <div class="panel-subtitle">
                    Summary of retrieved external evidence
                </div>
            </div>
            """, unsafe_allow_html=True)

            if status == "Insufficient evidence":
                st.warning(status)
            else:
                st.info(status)

            st.metric(
                "Fact-checks found",
                len(result["fact_checks"])
            )
            st.metric(
                "News articles found",
                len(result["news_articles"])
            )

        st.markdown("""
        <div class="panel">
            <div class="panel-title">ML Probability Distribution</div>
            <div class="panel-subtitle">
                Model-estimated class probabilities — not public opinion or survey results
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="probability-label">
            <span>Real News · {real_probability:.2%}</span>
            <span>Fake News · {fake_probability:.2%}</span>
        </div>
        <div class="probability-track">
            <div class="real-bar" style="width:{real_probability * 100}%"></div>
            <div class="fake-bar" style="width:{fake_probability * 100}%"></div>
        </div>
        """, unsafe_allow_html=True)

        st.caption(
            "These probabilities represent the model's estimates based on "
            "learned text patterns. They do not establish factual accuracy."
        )

        st.divider()

        show_fact_checks(result["fact_checks"])

        st.divider()

        show_news_articles(result["news_articles"])

        st.markdown("""
        <div class="panel">
            <div class="panel-title">Important Disclaimer</div>
            <div class="result-description">
                Newsify provides machine-learning predictions and retrieves
                external news and fact-checking evidence. It does not guarantee
                that an article is true or false. Always examine original
                sources and the context of each claim.
            </div>
        </div>
        """, unsafe_allow_html=True)


elif page == "Verification History":

    show_page_header(
        "Verification History",
        "Review news analyses performed during this session."
    )

    if not st.session_state.history:
        st.info("No verification history available yet.")
    else:
        for index, item in enumerate(reversed(st.session_state.history), 1):
            with st.expander(f"{index}. {item['claim'][:100]}"):
                st.write("Prediction:", item["prediction"])
                st.write("Evidence:", item["status"])
                st.caption(item["time"])

        if st.button("Clear History"):
            st.session_state.history = []
            st.session_state.last_result = None
            st.rerun()


elif page == "About Newsify":

    show_page_header(
        "About Newsify",
        "AI-assisted news analysis and evidence discovery."
    )

    st.markdown("""
    <div class="panel">
        <div class="panel-title">Our Mission</div>
        <div class="result-description">
            Newsify aims to help users examine news credibility by combining
            machine learning predictions, related news coverage and existing
            fact-checking publications.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Technology Stack")

    c1, c2, c3 = st.columns(3)

    with c1:
        metric_card("ML", "Scikit-learn", "TF-IDF + Logistic Regression")

    with c2:
        metric_card("News API", "GNews", "External news search")

    with c3:
        metric_card("Fact Check", "Google", "Fact Check Tools API")

    st.info(
        "Newsify is an evidence-discovery tool, not an autonomous "
        "truth detector."
    )
