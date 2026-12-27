from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from google_search import get_articles, get_content
from agent import analyze_text

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

class Prompt(BaseModel):
    text: str
    
def run_pipeline(prompt: str) -> dict:
    relevant_articles = get_articles(prompt, time_frame="7d", max_results=10)

    if not relevant_articles:
        raise HTTPException(status_code=404, detail="No articles found for that prompt")

    content = None
    for article in relevant_articles:
        candidate = get_content([article])[0]
        if (candidate.get("text") or "").strip():
            content = candidate
            break
        print(f"No text extracted from: {candidate.get('url')}", flush=True)

    if content is None:
        raise HTTPException(status_code=502, detail="Found articles, but couldn't read any of them")

    analysis = analyze_text(content)

    return {
        "tldr": analysis.tldr,
        "key_points": analysis.key_points,
        "facts": analysis.facts,
        "bias": analysis.bias,
    }
    
@app.post("/process")
def process_query(payload: Prompt):
    return run_pipeline(payload.text)

@app.get("/safety")
def hello():
    return "Hello!"