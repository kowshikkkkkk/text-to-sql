from openai import OpenAI
from dotenv import load_dotenv
import os
from database import get_connection
from nlp_processor import preprocess
from validator import validate_sql, rule_based_fix
from table_selector import select_tables
from feedback import log_feedback
from reward_model import score_sql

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

SCHEMA_MAP = {
    "customers": "Table: customers (id INT, name VARCHAR, email VARCHAR, created_at DATE)",
    "orders": "Table: orders (id INT, customer_id INT, amount FLOAT, order_date DATE)",
    "products": "Table: products (id INT, name VARCHAR, price FLOAT, stock INT)",
    "order_items": "Table: order_items (id INT, order_id INT, product_id INT, quantity INT)"
}

def build_schema(tables):
    return "\n".join([SCHEMA_MAP[t] for t in tables])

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
                    temperature=0,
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

print("Text-to-SQL System")
print("Type your question or 'quit' to exit")
print("-" * 50)

while True:
    question = input("Question: ").strip()
    
    if question.lower() in ['quit', 'exit', 'q']:
        print("Goodbye")
        break
    
    if not question:
        continue

    # Step 1 - NLP preprocessing
    filtered, (intents, confidence) = preprocess(question)
    intent = intents[0]

    # Step 2 - Select relevant tables and build dynamic schema
    selected_tables = select_tables(question)
    dynamic_schema = build_schema(selected_tables)
    dynamic_prompt = system_prompt.replace(schema, dynamic_schema)

    # Step 3 - Generate SQL
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        temperature=0,
        messages=[
            {"role": "system", "content": dynamic_prompt},
            {"role": "user", "content": question}
        ]
    )
    sql = response.choices[0].message.content
    # Show reward score if model exists
    reward_score = score_sql(question, sql)
    if reward_score is not None:
        print(f"Reward Score: {reward_score} (0=bad, 1=good)") 
    # Step 4 - Validate
    issues = validate_sql(sql, intents)
    if issues:
        print(f"Validation failed: {issues}")
        sql, remaining_issues = rule_based_fix(sql, issues)
        if remaining_issues:
            fix_response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                temperature=0,
                messages=[
                    {"role": "system", "content": dynamic_prompt},
                    {"role": "user", "content": question},
                    {"role": "assistant", "content": sql},
                    {"role": "user", "content": f"The SQL is missing {remaining_issues}. Fix it and return only SQL."}
                ]
            )
            sql = fix_response.choices[0].message.content

    # Step 5 - Print
    print(f"Intent   : {intent} ({confidence})")
    print(f"Tables   : {selected_tables}")
    print(f"SQL      : {sql}")

    # Step 6 - Execute
    results = execute_sql(sql, question)
    print(f"Results  : {results}")
    print("-" * 50)

# Step 7 - Collect feedback
    print(f"SQL correct? (y/n): ", end="")
    rating = input().strip().lower()
    if rating in ['y', 'n']:
        log_feedback(question, sql, results, 1 if rating == 'y' else 0)
    print("Was the SQL result correct? (y=yes, n=no): ", end="")