from transformers import T5ForConditionalGeneration, T5Tokenizer
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROK_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

# Load fine-tuned model
print("Loading fine-tuned T5...")
t5_model = T5ForConditionalGeneration.from_pretrained("models/t5-text-to-sql-final")
t5_tokenizer = T5Tokenizer.from_pretrained("models/t5-text-to-sql-final")

def t5_predict(question, db="our_db"):
    input_text = f"translate English to SQL: {question} | database: {db}"
    inputs = t5_tokenizer(input_text, return_tensors="pt", max_length=256, truncation=True)
    outputs = t5_model.generate(inputs['input_ids'], max_length=128)
    return t5_tokenizer.decode(outputs[0], skip_special_tokens=True)

schema = """
Table: customers (id INT, name VARCHAR, email VARCHAR, created_at DATE)
Table: orders (id INT, customer_id INT, amount FLOAT, order_date DATE)
Table: products (id INT, name VARCHAR, price FLOAT, stock INT)
Table: order_items (id INT, order_id INT, product_id INT, quantity INT)
"""

system_prompt = f"""You are a SQL expert. Convert the user's natural language question into a SQL query.
Use SQLite dialect only. Return only SQL, no explanations.
Schema: {schema}"""

def groq_predict(question):
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        temperature=0,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question}
        ]
    )
    return response.choices[0].message.content

test_questions = [
    "How many customers do we have",
    "Get top 5 products by price",
    "Show all orders from last month",
    "What is the average order amount",
    "Customers who never placed an order"
]

print(f"\n{'Question':<45} {'T5 Output':<40} {'Groq Output'}")
print("-" * 130)

for q in test_questions:
    t5_sql = t5_predict(q)
    groq_sql = groq_predict(q)
    print(f"{q:<45} {t5_sql:<40} {groq_sql}")