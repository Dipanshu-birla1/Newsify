from src.fact_checker import search_fact_checks

results = search_fact_checks(
    "Mohammed Siraj 2024 T20 World Cup welcome picture falsely shared as recent Test series celebrations"
)

print("Total fact checks found:", len(results))

for result in results:
    print("\nClaim:", result.get("claim"))
    print("Publisher:", result.get("publisher"))
    print("Rating:", result.get("rating"))
    print("Title:", result.get("title"))
    print("URL:", result.get("url"))