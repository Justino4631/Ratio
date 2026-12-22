from google_search import get_articles, get_content
from extract_keywords_from_question import get_keywords_keybert, get_keywords_spacy
from agent import analyze_text

prompt = input("Enter a question: ")
keywords = get_keywords_keybert(prompt) #NOTE: could change w/ get_keywords_spacy(prompt) instead

relevant_articles = get_articles(prompt, time_frame="7d", max_results=10)
texts = get_content(relevant_articles)

example_content = texts[0]
#print(analyze_text(example_content))
print(example_content)