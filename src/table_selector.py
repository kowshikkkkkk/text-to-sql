from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Each table represented as a document
TABLE_DOCS = {
    "customers": "customers id name email created_at user users signup registration person people",
    "orders": "orders id customer_id amount order_date purchase transaction buy sale sales monthly revenue date month year growth lag previous",
    "products": "products id name price stock inventory item goods",
    "order_items": "order_items id order_id product_id quantity revenue sales line detail breakdown"
}

def select_tables(question, top_n=2):
    docs = list(TABLE_DOCS.values())
    table_names = list(TABLE_DOCS.keys())

    # Add question to the corpus
    corpus = docs + [question.lower()]

    # TF-IDF vectorize
    vectorizer = TfidfVectorizer()
    matrix = vectorizer.fit_transform(corpus)

    # Compare question vector against table vectors
    question_vector = matrix[-1]
    table_vectors = matrix[:-1]

    scores = cosine_similarity(question_vector, table_vectors)[0]

    # Rank tables by similarity score
    ranked = sorted(zip(table_names, scores), key=lambda x: x[1], reverse=True)

    print(f"Table scores: {[(t, round(s, 3)) for t, s in ranked]}")

    selected = [t for t, s in ranked[:top_n] if s > 0]
    return selected

if __name__ == "__main__":
    print(select_tables("Show me all orders from last month"))
    print(select_tables("How many users signed up today"))
    print(select_tables("Get top 5 products by revenue"))