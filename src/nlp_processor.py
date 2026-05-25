import nltk
nltk.download('punkt_tab')
nltk.download('stopwords')
nltk.download('averaged_perceptron_tagger')

from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords

def preprocess(question):
    # Lowercase
    question = question.lower()
    
    # Tokenize
    tokens = word_tokenize(question)
    
    # Remove stopwords
    stop_words = set(stopwords.words('english'))
    filtered = [t for t in tokens if t not in stop_words]
    
    print(f"Original : {question}")
    print(f"Tokens   : {tokens}")
    print(f"Filtered : {filtered}")
    
    intents = detect_intent(filtered)
    print(f"Intents  : {intents}")
    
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
    