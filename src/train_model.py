import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix

# define project path 
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "WELFake_Dataset.csv"
MODEL_PATH = BASE_DIR / "models" / "newsify_model.joblib"

# LOAD DATASET
# LOAD DATASET
df = pd.read_csv(DATA_PATH)

print(df[["title", "label"]].head(10).to_string(index=False))
print("Original dataset shape:", df.shape)

print("\nLabel distribution:")
print(df["label"].value_counts().sort_index())

print("\nSample articles for each label:")
for label in sorted(df["label"].dropna().unique()):
    print(f"\nLabel {label}:")
    samples = df[df["label"] == label][["title", "text"]].head(5)
    print(samples.to_string(index=False))

 # REMOVE unnecessary index column 
df = df.drop(columns=["Unnamed: 0"], errors="ignore")

# HANDLES MISSING TEXT
df["title"] = df["title"].fillna("")
df["text"] = df["text"].fillna("")

#  COMBINING TEXT AND ARTICAL TEXT
df["combined_text"] = (
    df["title"].str.strip() + " " + df["text"].str.strip()
).str.strip()

# REMOVE EMPTY TEXT AND DUPLICATES
df = df[df["combined_text"] != ""]

# Check whether identical text has conflicting labels
label_counts = df.groupby("combined_text")["label"].nunique()

print(
    "Texts with conflicting labels:",
    int((label_counts > 1).sum())
)

df = df.drop_duplicates(subset=["combined_text"])

X = df["combined_text"]
y = df["label"]

print("Cleaned dataset shape:", df.shape)
print("\nLabel distribution:")
print("\nLabel meanings:")
print(df.groupby("label")[["title"]].count())
print(y.value_counts())

#SPLIT DATA BEFORE FITTING TF-IDF
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# ML PIPELINE
model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            max_features=50000,
            ngram_range=(1, 2),
            min_df=2,
            stop_words="english"
        )
    ),
    (
        "classifier",
        LogisticRegression(max_iter=1000)
    )
])


# train model
print("\nTraining Newsify model/..........")
model.fit(X_train, y_train)

# Evaluate model
y_pred = model.predict(X_test)
# Inspect the most confident incorrect predictions
probabilities = model.predict_proba(X_test)

results = pd.DataFrame({
    "text": X_test,
    "actual": y_test,
    "predicted": y_pred,
    "confidence": probabilities.max(axis=1)
})

wrong = results[results["actual"] != results["predicted"]]

print("\nWrong predictions with highest confidence:")

for _, row in wrong.nlargest(10, "confidence").iterrows():
    print("\nActual:", row["actual"])
    print("Predicted:", row["predicted"])
    print("Confidence:", f'{row["confidence"]:.2%}')
    print("Text:", row["text"][:250])

# Inspect confidence on false-real predictions
probabilities = model.predict_proba(X_test)

results = pd.DataFrame({
    "text": X_test,
    "actual": y_test,
    "predicted": y_pred,
    "confidence": probabilities.max(axis=1)
})

false_real = results[
    (results["actual"] == 0) &
    (results["predicted"] == 1)
].copy()

print("\nFalse-real prediction confidence:")
print(false_real["confidence"].describe())

print("\nExamples with highest confidence:")
for _, row in false_real.nlargest(3, "confidence").iterrows():
    print("\nConfidence:", f'{row["confidence"]:.2%}')
    print("Text:", row["text"][:300])


print("\nClassification Report:")
print(classification_report(y_test, y_pred, digits=4))


print("Confusion Matrix:")
print(confusion_matrix(y_test, y_pred))


print("Test accuracy:", round(model.score(X_test, y_test), 4))


# Inspect examples where the model was incorrect
results = pd.DataFrame({
    "text": X_test,
    "actual": y_test,
    "predicted": y_pred
})

errors = results[results["actual"] != results["predicted"]]

print("\nIncorrect prediction examples:")
print(errors[["actual", "predicted", "text"]].head(5).to_string(index=False))


# Show the distribution of prediction errors
print("\nError counts by actual and predicted class:")
print(pd.crosstab(
    y_test,
    y_pred,
    rownames=["Actual"],
    colnames=["Predicted"]
))

# Show a few false-real predictions
errors = pd.DataFrame({
    "text": X_test,
    "actual": y_test,
    "predicted": y_pred
})

false_real = errors[
    (errors["actual"] == 0) &
    (errors["predicted"] == 1)
]

print("\nFake-labelled articles predicted as Real:")
for _, row in false_real.head(3).iterrows():
    print("\nActual:", row["actual"])
    print("Predicted:", row["predicted"])
    print(row["text"][:500])

# Save trained pipeline
MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
joblib.dump(model, MODEL_PATH)


print(f"\nModel saved successfully at: {MODEL_PATH}")
