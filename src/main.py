from openai import OpenAI
from dotenv import load_dotenv
import os
from database import get_connection
from nlp_processor import preprocess 
from validator import validate_sql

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

Rules:
1. Use SQLite dialect only
2. Use only tables and columns defined in the schema below
3. For current date always use date('now') — never 'current_date' or 'now()' or 'today'
4. For last month use date('now', '-1 month')
5. Do not use INTERVAL keyword
6. Return only the SQL query, nothing else
7. No explanations, no markdown, no code blocks

Schema:
{schema}
"""

def execute_sql(sql, question, retries=2):
    for attempt in range(retries):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(sql)
            results = cursor.fetchall()
            conn.close()
            return results
        except Exception as e:
            print(f"Attempt {attempt + 1} failed: {e}")
            if attempt < retries - 1:
                print("Retrying with LLM...")
                response = client.chat.completions.create(
                    model="llama-3.1-8b-instant",
                    temeprature=0,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": question},
                        {"role": "assistant", "content": sql},
                        {"role": "user", "content": f"That query failed with error: {e}. The dialect is SQLite. Do not use INTERVAL keyword. Fix the query and return only SQL."}
                    ]
                )
                sql = response.choices[0].message.content
                print(f"Retry SQL: {sql}")
    return "Failed after retries"

questions = [
    "Show me all orders from last month",
    "How many users signed up today",
    "Give me the average of something"
]

for question in questions:
    # Step 1 - NLP preprocessing
    filtered, intents = preprocess(question)

    # Step 2 - Generate SQL
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        temperature=0,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question}
        ]
    )
    sql = response.choices[0].message.content

# Temporary test - force a bad SQL
    if "average" in question.lower():
       sql = "SELECT * FROM orders"


    # Step 3 - Validate intent vs SQL
    issues = validate_sql(sql, intents)
    if issues:
        print(f"Validation issues: {issues}")

    # Step 4 - Print
    print(f"Q        : {question}")
    print(f"Intents  : {intents}")
    print(f"SQL      : {sql}")

    # Step 5 - Execute
    results = execute_sql(sql, question)
    print(f"Results  : {results}")
    print("-" * 50)