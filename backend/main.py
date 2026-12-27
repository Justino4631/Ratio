import logging
import traceback
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from google_search import get_articles, get_content
from agent import analyze_text

logger = logging.getLogger(__name__)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class Prompt(BaseModel):
    text: str


def run_pipeline(prompt: str) -> dict:
    cleaned_prompt = prompt.strip()
    if not cleaned_prompt:
        raise HTTPException(status_code=400, detail="Prompt text cannot be empty.")

    try:
        relevant_articles = get_articles(cleaned_prompt, time_frame="7d", max_results=10)
        texts = get_content(relevant_articles)

        if not texts:
            raise HTTPException(
                status_code=404, detail="No article data found for provided prompt"
            )
        
        tldr = texts[0]['tldr']
        key_points = texts[0]['key_points']
        facts = texts[0]['facts']
        bias = texts[0]['bias']
        
        if not tldr:
            raise HTTPException(
                status_code=502,
                detail="Could not analyze any retrieved articles for the provided prompt.",
            )

        return {
            "tldr": tldr,
            "key_points": key_points,
            "facts": facts,
            "bias": bias,
        }

    except HTTPException:
        raise
    except Exception as exc:
        print(f"Pipeline crash: {type(exc).__name__}: {exc}", flush=True)
        traceback.print_exc()
        raise HTTPException(
            status_code=500, detail=f"{type(exc).__name__}: {exc}"
        )


@app.post("/process")
def process_query(payload: Prompt):
    return run_pipeline(payload.text)


@app.get("/safety")
def hello():
    return {"status": "ok", "message": "Hello!"}