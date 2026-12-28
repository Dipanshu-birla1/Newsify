from src.news_search import search_news

articles = search_news(
    "Three Aam Aadmi Party (AAP) leaders from Punjab, including rebel MLAs Harmeet Singh Pathanmajra and Chetan Singh Jouramajra, joined the Bharatiya Janata Party (BJP) on Monday, days after parting ways with the Arvind Kejriwal-led party. The third leader, suspended AAP MLA and former IPS officer Kunwar Vijay Pratap Singh, also resigned from the Punjab assembly on Monday."
)

print("Articles found:", len(articles))

for article in articles:
    print("\nTitle:", article.get("title"))
    print("Source:", article.get("source"))
    print("URL:", article.get("url"))