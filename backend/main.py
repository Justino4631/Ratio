from concurrent.futures import ThreadPoolExecutor

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agent import analyze_text, breakdown_debate
from database import cache_get, cache_set, init_db
from tavily_search import get_articles, get_content

TOPIC_TTL = 24 * 60 * 60

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
init_db()

class Prompt(BaseModel):
    text: str = Field(min_length=1, max_length=300)
    refresh: bool = False

def topic_key(text: str) -> str:
    return " ".join(text.lower().split()).rstrip("?.! ")

def analyze_article(article: dict) -> dict | None:
    url = article.get("url")
    saved = cache_get(f"url:{url}")
    if saved:
        return saved
    try:
        analysis = analyze_text(article)
    except Exception as e:
        print(f"Skipping {url}: {e}", flush=True)
        return None
    result = {"title": article.get("title"), "url": url,
              "published": article.get("published"), **analysis.model_dump()}
    cache_set(f"url:{url}", result)
    return result


def run_article_analyses(prompt: str) -> list[dict]:
    try:
        articles = get_content(get_articles(prompt, time_frame="7d", max_results=10))
    except Exception as e:
        print(f"Search failed: {e}", flush=True)
        raise HTTPException(502, "The news search failed")
    if not articles:
        raise HTTPException(404, "No readable articles found for that topic")

    analyses = []
    with ThreadPoolExecutor(max_workers=3) as pool:
        while articles and len(analyses) < 5:
            need = 5 - len(analyses)
            batch, articles = articles[:need], articles[need:]
            analyses += [a for a in pool.map(analyze_article, batch) if a]
    if not analyses:
        raise HTTPException(502, "Found articles but could not analyze them")
    return analyses


@app.post("/process")
def process_query(payload: Prompt):
    key = f"topic:{topic_key(payload.text)}"
    if not payload.refresh:
        saved = cache_get(key, TOPIC_TTL)
        if saved:
            return {"cached": True, "analyses": saved}
    analyses = run_article_analyses(payload.text)
    cache_set(key, analyses)
    return {"cached": False, "analyses": analyses}


@app.post("/breakdown")
def process_breakdown(payload: Prompt):
    key = topic_key(payload.text)
    analyses = cache_get(f"topic:{key}")
    if not analyses:
        raise HTTPException(404, "Analyze this topic first")
    
    debate_key = f"debate:{key}:" + "|".join(sorted(str(a["url"]) for a in analyses))
    saved = cache_get(debate_key)
    if saved:
        return saved
    try:
        result = breakdown_debate(analyses).model_dump()
    except Exception as e:
        print(f"Breakdown failed: {e}", flush=True)
        raise HTTPException(500, "Could not generate the breakdown")
    cache_set(debate_key, result)
    return result


@app.get("/safety")
def hello():
    return "Hello!"