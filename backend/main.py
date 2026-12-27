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
    
    texts = get_content(relevant_articles)

    if not texts:
        raise HTTPException(status_code=404, detail="No article data found for provided prompt")
    
    content = texts[0]
    analysis = analyze_text(content)
    tldr, key_points, facts, bias = analysis.tldr, analysis.key_points, analysis.facts, analysis.bias
    
    return {
        "tldr": tldr,
        "key_points": key_points,
        "facts": facts,
        "bias": bias
    }
    
@app.post("/process")
def process_query(payload: Prompt):
    return run_pipeline(payload.text)

@app.get("/safety")
def hello():
    return "Hello!"