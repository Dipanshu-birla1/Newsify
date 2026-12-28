
from src.predictor import predict_news

# Test 1: Empty input
# try:
#     predict_news("")
# except ValueError as error:
#     print("Empty input test passed:", error)

# Test 2: Valid input
# article = (
#     "Scientists published a research paper about "
#     "improving battery efficiency."
# )
from src.predictor import model

article = """
BREAKING: A shocking discovery has surprised everyone!
Social media posts claim that a secret announcement will change everything.
Users are sharing the claim widely, but no official statement or
reliable evidence has been provided.
"""

print("Classes:", model.classes_)
print("Prediction:", model.predict([article])[0])
print("Probabilities:", model.predict_proba([article])[0])

result = predict_news(article)

print("Prediction:", result["label"])
print("Confidence:", f'{result["confidence"]:.2%}')
