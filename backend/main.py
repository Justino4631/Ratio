from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from tavily_search import get_articles, get_content
from agent import analyze_text, breakdown_debate

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

class Prompt(BaseModel):
    text: str

class ArticleAnalyses(BaseModel):
    analyses: list[dict]

# def run_pipeline(prompt: str) -> dict:
#     relevant_articles = get_articles(prompt, time_frame="7d", max_results=10)

#     if not relevant_articles:
#         raise HTTPException(status_code=404, detail="No articles found for that prompt")

#     content = None
#     for article in relevant_articles:
#         candidate = get_content([article])[0]
#         if (candidate.get("text") or "").strip():
#             content = candidate
#             break
#         print(f"No text extracted from: {candidate.get('url')}", flush=True)

#     if content is None:
#         raise HTTPException(status_code=502, detail="Found articles, but couldn't read any of them")

#     analysis = analyze_text(content)

#     return {
#         "tldr": analysis.tldr,
#         "key_points": analysis.key_points,
#         "facts": analysis.facts,
#         "bias": analysis.bias,
#     }

def run_article_analyses(prompt: str) -> list[dict]:
    relevant_articles = get_articles(prompt, time_frame="7d", max_results=10)
    
    if not relevant_articles:
        raise HTTPException(status_code=404, detail="ERROR: No articles found for that prompt")
    
    analyses = []
    
    for article in relevant_articles:
        extracted = get_content([article])
        if not extracted:
            continue
        
        candidate = extracted[0]
        
        if not (candidate.get("text") or "").strip():
            print(f"No text extracted from: {candidate.get('url')}", flush=True)
            continue
        
        try:
            analysis = analyze_text(candidate)
        except Exception as e:
            print(f"Skipping {candidate.get('url')} as an error occurred: {e}", flush=True)
            continue
        
        analyses.append({
            "title": candidate.get("title"),
            "url": candidate.get("url"),
            "published": candidate.get("published_date") or candidate.get("published"),
            "tldr": analysis.tldr,
            "key_points": analysis.key_points,
            "facts": analysis.facts,
            "bias": analysis.bias
        })
        
        if len(analyses) == 5:
            break
    
    if not analyses:
        raise HTTPException(status_code=502, detail="Found articles but could not extract information from them")
    return analyses

@app.post("/process")
def process_query(payload: Prompt):
    return run_article_analyses(payload.text)

@app.post("/breakdown")
def process_breakdown(payload: ArticleAnalyses):
    if not payload.analyses:
        raise HTTPException(status_code=400, detail="At least one article analyses required.")
    
    try:
        return breakdown_debate(payload.analyses)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Something went wrong when generating... {e}")

@app.get("/safety")
def hello():
    return "Hello!"