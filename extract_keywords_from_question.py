from keybert import KeyBERT

model = KeyBERT()

def get_keywords(query: str) -> list:
    return model.extract_keywords(
        query,
        keyphrase_ngram_range=(1, 2),
        stop_words='english'
    )