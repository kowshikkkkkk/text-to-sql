import nltk
import nltk.data
import pickle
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

# Load trained classifier
with open("src/classifier.pkl", "rb") as f:
    vectorizer, classifier = pickle.load(f)

def preprocess(question):
    question_lower = question.lower()
    tokens = word_tokenize(question_lower)
    stop_words = set(stopwords.words('english'))
    filtered = [t for t in tokens if t not in stop_words]
    intents = predict_intent(question)
    return filtered, intents

def predict_intent(question):
    vec = vectorizer.transform([question])
    predicted = classifier.predict(vec)[0]
    proba = classifier.predict_proba(vec)[0]
    confidence = round(max(proba), 2)
    return [predicted], confidence

if __name__ == "__main__":
    test_questions = [
        "Show me all customers",
        "How many orders do we have",
        "Get top 5 products by revenue",
        "What is the average order amount",
        "Show me each customer and their running total of orders over time",
        "customers who never placed an order",
        "month over month sales growth"
    ]
    
    for q in test_questions:
        intents, confidence = predict_intent(q)
        print(f"Q: {q}")
        print(f"Intent: {intents[0]} (confidence: {confidence})")
        print("-" * 50)