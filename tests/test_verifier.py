
from src.verifier import verify_news

claim = """
India won the 2024 T20 Cricket World Cup.
"""

result = verify_news(claim)

print("\nML Prediction:")
print(result["ml_prediction"])

print("\nEvidence Status:")
print(result["evidence_status"])

print("\nNews Articles Found:", len(result["news_articles"]))

print("\nFact Checks Found:", len(result["fact_checks"]))

for fact in result["fact_checks"]:
    print("\nPublisher:", fact["publisher"])
    print("Rating:", fact["rating"])
    print("URL:", fact["url"])
