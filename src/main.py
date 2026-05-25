from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROK_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

schema = """
Table: customers (id INT, name VARCHAR, email VARCHAR, created_at DATE)
Table: orders (id INT, customer_id INT, amount FLOAT, order_date DATE)
Table: products (id INT, name VARCHAR, price FLOAT, stock INT)
Table: order_items (id INT, order_id INT, product_id INT, quantity INT)
"""

system_prompt = f"""You are a SQL expert. Convert the user's natural language question into a SQL query.
Use SQLite dialect only.
Use only the tables and columns defined in the schema below.
Return only the SQL query, nothing else. No explanations, no markdown, no code blocks.

Schema:
{schema}
"""

questions = [
    "Show me all orders from last month",
    "How many users signed up today",
    "Get top 5 products by revenue"
]

for question in questions:
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question}
        ]
    )
    print(f"Q: {question}")
    print(f"SQL: {response.choices[0].message.content}")
    print("-" * 50)