import os
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

time_map = {
    "1d": "day",
    "7d": "week",
    "30d": "month",
    "1y": "year"
}

def get_client() -> TavilyClient:
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
    if not TAVILY_API_KEY:
        raise RuntimeError("Missing Tavily API Key")
    return TavilyClient(api_key=TAVILY_API_KEY)

def get_articles(prompt: str, time_frame: str = "7d", max_results: int = 10) -> list[dict]:
    client = get_client()
    time_range = time_map.get(time_frame, "week")
    
    response = client.search(
        query=prompt,
        topic="news",
        time_range=time_range, #type: ignore
        max_results=max_results,
        include_raw_content=True
    )
    return response.get("results", [])

def get_content(articles: list[dict]) -> list[dict]:
    cleaned = []
    for item in articles:
        if not isinstance(item, dict):
            continue
            
        text = (item.get("raw_content") or item.get("content") or "").strip()
        if not text:
            continue
        
        cleaned.append(
            {
                "title": item.get("title"),
                "url": item.get("url"),
                "published": item.get("published_date"),
                "text": text
            }
        )
    return cleaned
