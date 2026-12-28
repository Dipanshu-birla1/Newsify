# Newsify

Newsify is a Streamlit-based claim verification desk that combines a TF-IDF + Logistic Regression classifier trained on the WELFake dataset with live news retrieval via the GNews API and published fact-check lookups via the Google Fact Check Tools API.

## Local Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Configure API secrets by copying the example template and adding your keys:
   ```bash
   cp .streamlit/secrets.toml.example .streamlit/secrets.toml
   ```

3. Launch the application:
   ```bash
   streamlit run app.py
   ```

## Project Structure

- `app.py` — Main Streamlit application and verification desk UI
- `src/` — News search (`news_search.py`), fact-check client (`fact_checker.py`), and prediction utilities
- `models/` — Trained TF-IDF vectorizer and Logistic Regression model artifacts
- `assets/` — Static assets and custom CSS styling
- `tests/` — Unit and integration tests
- `.streamlit/` — Streamlit configuration and secrets template (`secrets.toml.example`)

## Disclaimer

The machine learning probabilities displayed by Newsify reflect statistical text patterns learned from the WELFake training dataset rather than verified factual truth. Always cross-check claims against primary sources and independent fact-checks.
