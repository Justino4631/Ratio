"""
Pipeline file, copy and pasted into run_pipeline method in server.py
"""

from google_search import get_articles, get_content
from extract_keywords_from_question import get_keywords_keybert, get_keywords_spacy
from agent import analyze_text

def main() -> None:
    prompt = input("Enter a question: ")
    keywords = get_keywords_keybert(prompt)
    
    relevant_articles = get_articles(prompt, time_frame="7d", max_results=10)
    texts = get_content(relevant_articles)
    
    content = texts[0]
    analysis = analyze_text(content)
    tldr, key_points, facts, bias = analysis.tldr, analysis.key_points, analysis.facts, analysis.bias

if __name__ == "__main__":
    main()