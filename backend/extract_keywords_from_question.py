from keybert import KeyBERT
import spacy
import pytextrank

model = KeyBERT()

def get_keywords_keybert(query: str) -> list:
    return model.extract_keywords(
        query,
        keyphrase_ngram_range=(1, 2),
        stop_words='english'
    )
    
def get_keywords_spacy(query: str) -> list:
    nlp = spacy.load("en_core_web_sm")
    nlp.add_pipe("textrank")
    doc = nlp(query)
    
    keywords = [phrase.text for phrase in doc._.phrases[:5]]
    return keywords
