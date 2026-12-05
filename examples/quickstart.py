"""Google Play Search Scraper: quickstart.

    export SCRAPIER_API_KEY=sk_live_...
    python examples/quickstart.py
"""
from scrapier_google_play_search import GooglePlaySearch

client = GooglePlaySearch()  # reads SCRAPIER_API_KEY

for app in client.iter_play_search("photo editor", max_items=40):
    print(app["appId"], app["title"], app["score"])
