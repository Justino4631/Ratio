from ollama import chat
from pydantic import BaseModel, Field

class Summary(BaseModel):
    tldr: str = Field(description="2-3 sentence summary using only the text.")
    key_points: str = Field(description="3-5 concise bullet points.")
    facts: str = Field(description="Concrete facts from the text only.")
    bias: str = Field(description="Identify any bias or misleading narrative present in only the provided text. This could include relation to a political party, news channel, etc... Demonstrate why and how the bias is present and impacts the retelling of the story")

def clean_content(content: dict) -> str:
    lines = []
    
    if content['title']:
        lines.append(f"Title: {content['title']}")
    if content['publisher']:
        lines.append(f"Publisher: {content['publisher']}")
    if content['author']:
        lines.append(f"Author: {content['author']}")
        
    date = content['published'] or content['date']
    if date:
        lines.append(f"Date: {date}")
    
    lines.append(f"\nArticle: {content['text'].strip()}")
    return "\n".join(lines)
            
def analyze_text(content: dict, model: str = "gemma4:12b") -> Summary:
    cleaned = clean_content(content)
    
    prompt = (
        "Summarize the text, list key points, and extract concrete facts using ONLY the text.\n"
        f"Return valid JSON matching the schema.\n\n{cleaned}"
    )
    
    response = chat(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        format=Summary.model_json_schema(),
        think=False,
        options={
            "temperature": 0.1,
            "num_predict": 2048,
        },
    )
    
    raw = (response.message.content or "").strip()
    
    if not raw:
        raise RuntimeError(
            f"Empty content (done_reason={response.done_reason}). "
            f"Thinking={getattr(response.message, 'thinking', None)!r}"
        )
    return Summary.model_validate_json(raw)