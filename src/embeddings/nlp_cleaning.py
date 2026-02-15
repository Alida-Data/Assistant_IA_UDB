# src/embeddings/nlp_cleaning.py

import re
import spacy

# Charger le modèle français
# À installer une seule fois :
# python -m spacy download fr_core_news_sm
nlp = spacy.load("fr_core_news_sm")


def clean_text_nlp(text: str) -> str:
    """
    Nettoyage NLP :
    - minuscules
    - suppression emails / téléphones
    - tokenisation
    - lemmatisation
    - suppression stopwords et ponctuation
    """
    if not text:
        return ""

    # Nettoyage regex
    text = text.lower()
    text = re.sub(r'\+?\d[\d\- ]{8,}', ' ', text)
    text = re.sub(r'\S+@\S+', ' ', text)
    text = re.sub(r'\s+', ' ', text)

    # NLP spaCy
    doc = nlp(text)

    tokens = [
        token.lemma_
        for token in doc
        if not token.is_stop
        and not token.is_punct
        and len(token.text) > 2
    ]

    return " ".join(tokens)

if __name__ == "__main__":
    text = "Les formations professionnelles en data science à Dakar sont très demandées."
    cleaned = clean_text_nlp(text)
    print("Texte original :", text)
    print("Texte nettoyé  :", cleaned)
