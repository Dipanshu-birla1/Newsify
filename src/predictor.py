
from pathlib import Path

import joblib

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_ROOT / "models" / "newsify_model.joblib"

# Load the trained pipeline
model = joblib.load(MODEL_PATH)


def predict_news(news_text):
    """Predict whether a news article is fake or real."""

    if not isinstance(news_text, str) or not news_text.strip():
        raise ValueError("Please provide a non-empty news article.")

    prediction = int(model.predict([news_text])[0])
    probabilities = model.predict_proba([news_text])[0]

    confidence = float(max(probabilities))

    return {
        "prediction": prediction,
        "label": "Fake News" if prediction == 0 else "Real News",
        "confidence": confidence,
    }
