from googlenewsdecoder import gnewsdecoder
from pygooglenews import GoogleNews
from trafilatura import bare_extraction, fetch_url
import json

gn = GoogleNews(lang="en", country="US")

def get_articles(query: str, time_frame: str = "7d", max_results: int = 10):
    search = gn.search(query, when=time_frame)
    articles = []

    for entry in search["entries"][:max_results]:
        source = entry.get("source") or {}
        publisher = (
            source.get("title")
            or source.get("name")
            or (source if isinstance(source, str) else None)
        )
        articles.append(
            {
                "title": entry.get("title"),
                "link": entry.get("link"),
                "publisher": publisher,
                "published": entry.get("published"),
            }
        )

    return articles

def get_content(articles: list[dict]) -> list[dict]:
    enriched = []

    for article in articles:
        fake_url = article["link"]
        decoded = gnewsdecoder(fake_url, interval=1)

        if not decoded.get("success"):  # type: ignore
            enriched.append(
                {
                    **article,
                    "url": fake_url,
                    "author": None,
                    "sitename": article.get("publisher"),
                    "text": None,
                }
            )
            continue

        real_url = decoded["decoded_url"]  # type: ignore
        downloaded = fetch_url(real_url)
        doc = (
            bare_extraction(downloaded, url=real_url, with_metadata=True)
            if downloaded
            else None
        )

        author = getattr(doc, "author", None) if doc else None
        sitename = getattr(doc, "sitename", None) if doc else None
        text = getattr(doc, "text", None) if doc else None

        enriched.append(
            {
                **article,
                "url": real_url,
                "author": author,
                "publisher": article.get("publisher") or sitename,
                "date": getattr(doc, "date", None) if doc else article.get("published"),
                "text": text,
            }
        )

    return enriched
  
# if __name__ == "__main__":
#   query = "Does the outlook on the economy change or remain the same?"
#   articles = get_articles(query)
#   content = get_content(articles)
#   print(list(content[0].keys()))
  
#   with open("example.json", "w") as file:
#     file.write(json.dumps(content[0], indent=4))