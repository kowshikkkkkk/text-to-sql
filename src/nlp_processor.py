

import nltk
import nltk.data
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords

def download_nltk_resources():
    resources = ['punkt_tab', 'stopwords', 'averaged_perceptron_tagger']
    for resource in resources:
        try:
            nltk.data.find(f'tokenizers/{resource}')
        except LookupError:
            nltk.download(resource, quiet=True)

download_nltk_resources()

def preprocess(question):
    # Lowercase
    question = question.lower()
    
    # Tokenize
    tokens = word_tokenize(question)
    
    # Remove stopwords
    stop_words = set(stopwords.words('english'))
    filtered = [t for t in tokens if t not in stop_words]
    

    
    intents = detect_intent(filtered)
    
    
    return filtered, intents


def detect_intent(filtered_tokens):
    intents = []
    
    if any(t in filtered_tokens for t in ['many', 'count', 'total']):
        intents.append('COUNT')
    
    if any(t in filtered_tokens for t in ['top', 'first', 'best']):
        intents.append('LIMIT')
    
    if any(t in filtered_tokens for t in ['sum', 'revenue', 'sales']):
        intents.append('SUM')
    
    if any(t in filtered_tokens for t in ['average', 'avg', 'mean']):
        intents.append('AVG')
    
    if not intents:
        intents.append('SELECT')
    
    return intents


if __name__ == "__main__":
    preprocess("Show me all orders from last month")
    print("-" * 50)
    preprocess("How many users signed up today")
    print("-" * 50)
    preprocess("Get top 5 products by revenue")
    