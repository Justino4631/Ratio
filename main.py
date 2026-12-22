from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google_search import get_articles, get_content
from extract_keywords_from_question import get_keywords_keybert, get_keywords_spacy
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
    keywords = get_keywords_keybert(prompt)
    
    relevant_articles = get_articles(prompt, time_frame="7d", max_results=10)
    texts = get_content(relevant_articles)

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
    result = run_pipeline(payload.text)
    return result