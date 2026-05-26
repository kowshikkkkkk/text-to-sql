import json
import os
from datetime import datetime

FEEDBACK_FILE = "data/feedback.json"

def load_feedback():
    if not os.path.exists(FEEDBACK_FILE):
        return []
    with open(FEEDBACK_FILE, "r") as f:
        return json.load(f)

def save_feedback(feedback_list):
    with open(FEEDBACK_FILE, "w") as f:
        json.dump(feedback_list, f, indent=2)

def log_feedback(question, sql, result, rating):
    feedback_list = load_feedback()
    
    entry = {
        "timestamp": datetime.now().isoformat(),
        "question": question,
        "sql": sql,
        "result": str(result),
        "rating": rating  # 1 = good, 0 = bad
    }
    
    feedback_list.append(entry)
    save_feedback(feedback_list)
    print(f"Feedback saved: {'👍' if rating == 1 else '👎'}")

def get_feedback_stats():
    feedback_list = load_feedback()
    if not feedback_list:
        print("No feedback yet")
        return
    
    total = len(feedback_list)
    good = sum(1 for f in feedback_list if f['rating'] == 1)
    bad = total - good
    
    print(f"Total feedback: {total}")
    print(f"Good (👍): {good} ({round(good/total*100)}%)")
    print(f"Bad  (👎): {bad} ({round(bad/total*100)}%)")

if __name__ == "__main__":
    get_feedback_stats()