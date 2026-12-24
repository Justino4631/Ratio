import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()


class Summary(BaseModel):
    tldr: str = Field(description="2-3 sentence summary using only the text.")
    key_points: str = Field(description="3-5 concise bullet points.")
    facts: str = Field(description="Concrete facts from the text only.")
    bias: str = Field(
        description=(
            "Identify any bias or misleading narrative present in only the"
            " provided text. This could include relation to a political party,"
            " news channel, etc... Demonstrate why and how the bias is present"
            " and impacts the retelling of the story"
        )
    )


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

    lines.append(f"\nArticle: {article_text.strip()}")
    return "\n".join(lines)


def analyze_text(content: dict, model: str = "gemini-3.5-flash-lite") -> Summary:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY environment variable.")

    client = genai.Client(api_key=api_key)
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