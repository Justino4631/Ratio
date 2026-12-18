from newsapi import NewsApiClient
from dotenv import load_dotenv
import os
from sentence_transformers import SentenceTransformer


load_dotenv()
NEWS_API_KEY = os.getenv("NEWS_API_KEY")
model = SentenceTransformer("Qwen/Qwen3-Embedding-0.6B")

class News():
    
    def __init__(self, model) -> None:
        self.api = NewsApiClient(api_key=NEWS_API_KEY)
        self.model = model
        
    def get_articles(self, page_size: int = 100, max_pages: int = 1) -> list:
        all_articles = []
        for page in range(1, max_pages + 1):
            response = self.api.get_top_headlines(
                page_size=min(page_size, 100),
                page=page,
            )
            articles = response.get("articles", [])
            if not articles:
                break
            all_articles.extend(articles)
            if len(all_articles) >= response.get("totalResults", 0):
                break
        return all_articles

    def get_relevant_articles(self, query: str) -> None:
        articles = self.get_articles(100, 1)
        print(len(articles))
        article_titles = [article['title'] for article in articles]
        
        query_embedding = self.model.encode_query(query)
        document_embedings = self.model.encode_document(article_titles)
        
        scores = self.model.similarity(query_embedding, document_embedings)[0][0:5]
        for index in scores.argsort(descending=True):
            print(f"{scores[index]:.4f}: {article_titles[index]}")

news = News(model=model)
news.get_relevant_articles("")