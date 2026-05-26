from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import pickle
from final_training_data import final_training_data

# Separate questions and labels
questions = [q for q, _ in final_training_data]
labels = [l for _, l in final_training_data]

# Split into train and test
X_train, X_test, y_train, y_test = train_test_split(
    questions, labels, test_size=0.2, random_state=42, stratify=labels
)

print(f"Training examples: {len(X_train)}")
print(f"Test examples: {len(X_test)}")

# TF-IDF vectorizer
vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=5000)
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

# Train classifier
classifier = LogisticRegression(max_iter=1000, random_state=42)
classifier.fit(X_train_vec, y_train)

# Evaluate
y_pred = classifier.predict(X_test_vec)
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# Save model
with open("src/classifier.pkl", "wb") as f:
    pickle.dump((vectorizer, classifier), f)

print("Model saved to src/classifier.pkl")