import re
import nltk
import pymorphy3
from nltk.stem import WordNetLemmatizer

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')
    nltk.download('omw-1.4')

morph = pymorphy3.MorphAnalyzer()
lemmatizer = WordNetLemmatizer()

def preprocess_text(text: str) -> list[str]:
    if not text:
        return []
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    tokens = text.split()
    processed = []
    for token in tokens:
        if re.search('[а-яА-Я]', token):
            processed.append(morph.parse(token)[0].normal_form)
        else:
            processed.append(lemmatizer.lemmatize(token))
    return processed
