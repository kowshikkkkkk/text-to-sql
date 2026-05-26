import json
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

FEEDBACK_FILE = "data/feedback.json"

def load_feedback():
    with open(FEEDBACK_FILE, "r") as f:
        return json.load(f)

def prepare_reward_data(feedback_list):
    # Combine question + sql as input feature
    X = [f"{f['question']} | {f['sql']}" for f in feedback_list]
    y = [f['rating'] for f in feedback_list]
    return X, y

def train_reward_model():
    feedback_list = load_feedback()
    
    if len(feedback_list) < 10:
        print(f"Not enough feedback to train. Have {len(feedback_list)}, need at least 10.")
        print("Keep using the system and providing feedback.")
        return
    
    X, y = prepare_reward_data(feedback_list)
    
    print(f"Training reward model on {len(X)} examples...")
    print(f"Good examples: {sum(y)}, Bad examples: {len(y) - sum(y)}")
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    vectorizer = TfidfVectorizer(ngram_range=(1,2))
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)
    
    model = LogisticRegression(max_iter=1000)
    model.fit(X_train_vec, y_train)
    
    y_pred = model.predict(X_test_vec)
    print("\nReward Model Evaluation:")
    print(classification_report(y_test, y_pred))
    
    with open("src/reward_model.pkl", "wb") as f:
        pickle.dump((vectorizer, model), f)
    
    print("Reward model saved to src/reward_model.pkl")

def score_sql(question, sql):
    try:
        with open("src/reward_model.pkl", "rb") as f:
            vectorizer, model = pickle.load(f)
        
        input_text = f"{question} | {sql}"
        vec = vectorizer.transform([input_text])
        proba = model.predict_proba(vec)[0]
        score = round(proba[1], 2)  # probability of being good
        return score
    except:
        return None

if __name__ == "__main__":
    train_reward_model()