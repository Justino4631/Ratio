import feedparser
from googlenewsdecoder import gnewsdecoder
from pygooglenews import GoogleNews
from trafilatura import extract, fetch_url

gn = GoogleNews(lang="en", country="US")


def get_articles(query: str, time_frame: str = "7d", max_results: int = 10):
  search = gn.search(query, when=time_frame)
  articles = []
  for entry in search["entries"][: min(len(search["entries"]), max_results)]:
    articles.append((entry["title"], entry["link"]))
  return articles


def get_content(articles: list[tuple]) -> list[tuple]:
  articles_with_content = []
  for title, fake_url in articles:
    decoded = gnewsdecoder(fake_url, interval=1)

    if not decoded.get("success"):  #type: ignore
      articles_with_content.append((title, fake_url, None))
      continue

    real_url = decoded["decoded_url"] #type: ignore
    downloaded = fetch_url(real_url)

    text = extract(downloaded, include_comments=False) if downloaded else None

    articles_with_content.append((title, real_url, text))

  return articles_with_content


articles = get_articles("Trump")
print(get_content(articles))