import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
import json

load_dotenv()


class Summary(BaseModel):
    tldr: str = Field(description="2-3 sentence summary using only the text.")
    key_points: list[str] = Field(description="3-5 concise points.")
    facts: list[str] = Field(description="Concrete facts from the text only.")
    bias: str = Field(
        description=(
            "Identify any bias or misleading narrative present in only the"
            " provided text. This could include relation to a political party,"
            " news channel, etc... Demonstrate why and how the bias is present"
            " and impacts the retelling of the story"
        )
    )
    bias_score: int = Field(ge=1, le=10, description="How slanted the presentation and rhetoric are: 1 is neutral, 10 is heavily slanted.")
    bias_reason: str = Field(description="One sentence explaining the bias score.")

class Evidence(BaseModel):
    claim: str = Field(description="A concrete fact, quote or claim this side uses as support.")
    sources: list[int] = Field(description="The id numbers of the articles that contain this claim.")

class ArgumentAnalysis(BaseModel):
    side: str = Field(description="Name of a major side or perspective in the debate (e.g., political group, organization, or viewpoint) present in the provided texts")
    arguments: list[str] = Field(description="2-4 concise 1-2 sentence summaries of this side's core arguments, based on only the provided texts.")
    evidence: list[Evidence] = Field(description="Support for this side, each tied to its source articles.")
    flaws: list[str] = Field(description="Potential weaknesses, biases, logical fallacies, or missing context in this side's arguments, grounded in the provided texts.")
    strength_score: int = Field(ge=1, le=10, description="Strength of this side's argument given its evidence and flaws: 1 is weak, 10 is strong. Judge every side by the same standard.")
    strength_reason: str = Field(description="One sentence explaining the strength score.")

class DebateBreakdown(BaseModel):
    topic: str = Field(description="The core question or issue being debated.")
    sides: list[ArgumentAnalysis] = Field(description="A list of all major sides identified in the provided texts, each with its own arguments, evidence, and flaws.")

def get_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY environment variable.")
    return genai.Client(api_key=api_key)

def clean_content(content: dict) -> str:
    if not isinstance(content, dict):
        raise ValueError("Article content must be a dictionary.")

    lines = []

    if content.get("title"):
        lines.append(f"Title: {content['title']}")
    if content.get("publisher"):
        lines.append(f"Publisher: {content['publisher']}")
    if content.get("author"):
        lines.append(f"Author: {content['author']}")

    date = content.get("published") or content.get("date")
    if date:
        lines.append(f"Date: {date}")

    article_text = content.get("text")
    if not isinstance(article_text, str) or not article_text.strip():
        raise ValueError("Article dictionary is missing usable 'text' content.")

    lines.append(f"\nArticle: {article_text.strip()[:12000]}")
    return "\n".join(lines)

def analyze_text(content: dict, model: str = "gemini-3.5-flash-lite") -> Summary:
    client = get_client()
    cleaned = clean_content(content)

    prompt = (
        "Summarize the text, list key points, and extract concrete facts using"
        " ONLY the text.\n"
        "Return valid JSON matching the schema.\n\n"
        f"{cleaned}"
    )

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            max_output_tokens=2048,
            response_mime_type="application/json",
            response_schema=Summary,
        ),
    )

    raw = (response.text or "").strip()
    if not raw:
        raise RuntimeError("Empty response returned from the API.")

    return Summary.model_validate_json(raw)

def breakdown_debate(content: list, model: str = "gemini-3.5-flash-lite") -> DebateBreakdown:
    client = get_client()
    
    prompt = (
        "Break down the debate over the topic covered in these analyses of articles. "
        "Use ONLY the given text and data to base your points. "
        "Return valid JSON matching the schema.\n\n"
        f"{json.dumps(content)}"
    )
    
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            max_output_tokens=16384,
            response_mime_type="application/json",
            response_schema=DebateBreakdown
        ),
    )
    
    raw = (response.text or "").strip()
    if not raw:
        raise RuntimeError("Empty JSON returned from the API.")
    
    return DebateBreakdown.model_validate_json(raw)