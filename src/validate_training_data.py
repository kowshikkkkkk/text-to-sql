from openai import OpenAI
from dotenv import load_dotenv
import os
import json
from all_raw_data import all_raw_data as generated_data
import time

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROK_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

VALID_INTENTS = [
    "SELECT", "COUNT", "AGGREGATE", "HAVING",
    "WINDOW_RUNNING", "WINDOW_RANK", "WINDOW_LAG",
    "EXCLUSION", "JOIN", "SUBQUERY"
]
def validate_example(question, label):
    intent_definitions = {
        "SELECT": "Retrieval-based queries intended to return detailed row-level data without aggregation. Typically includes operations such as listing, fetching, displaying, or viewing records from one or more tables with optional filtering, sorting, or pagination.",
        "COUNT": "Cardinality-focused queries used to measure the number of records, entities, events, or distinct occurrences within a dataset. Commonly used for reporting, monitoring, auditing, and KPI generation.",
        "AGGREGATE": "Analytical queries that compute summarized metrics using aggregate functions such as SUM, AVG, MIN, MAX, and GROUP BY. Frequently used in dashboards, business intelligence, financial reporting, and performance analysis.",
        "HAVING": "Post-aggregation filtering queries applied after GROUP BY operations. Used to restrict grouped datasets based on aggregate conditions such as counts, totals, averages, or threshold-based business rules.",
        "WINDOW_RUNNING": "Window-function-based analytical queries designed for cumulative and sequential calculations across ordered datasets. Common use cases include running totals, rolling metrics, MTD, YTD, and trend accumulation analysis.",
        "WINDOW_RANK": "Ranking-oriented window function queries used to assign ordered positions within a dataset or partition. Supports top-N reporting, leaderboard generation, dense ranking, row numbering, and percentile-based analysis.",
        "WINDOW_LAG": "Comparative analytical queries leveraging LAG and LEAD window functions to evaluate changes between sequential records. Commonly applied in period-over-period analysis, growth tracking, and trend comparison.",
        "EXCLUSION": "Exception-detection queries used to identify missing, unmatched, orphaned, or non-participating records. Typically implemented using NOT EXISTS, NOT IN, anti-joins, or NULL validation logic.",
        "JOIN": "Relational queries that combine datasets from multiple tables using defined key relationships. Used to construct enriched business views, transactional models, and cross-functional reporting datasets.",
        "SUBQUERY": "Nested-query-based operations where one query is embedded within another to support intermediate filtering, comparison, existence validation, or derived calculations. Commonly used in advanced analytical and conditional query logic."
    }

    definitions_text = "\n".join([f"- {k}: {v}" for k, v in intent_definitions.items()])

    prompt = f"""You are a SQL expert. Given a natural language question, identify the PRIMARY SQL intent required.

Choose ONLY one from these intents:
{definitions_text}

Question: "{question}"

Return ONLY a JSON object like this:
{{"intent": "INTENT_NAME", "confidence": "high/medium/low"}}
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        temperature=0,
        messages=[{"role": "user", "content": prompt}]
    )

    text = response.choices[0].message.content.strip()
    
    try:
        start = text.index('{')
        end = text.rindex('}') + 1
        result = json.loads(text[start:end])
        predicted = result.get("intent", "").upper()
        confidence = result.get("confidence", "low")
        return predicted, confidence
    except:
        return None, "low"

if __name__ == "__main__":
    validated = []
    rejected = []

    for i, (question, label) in enumerate(generated_data):
        predicted, confidence = validate_example(question, label)
        
        if predicted == label:
            validated.append((question, label))
        else:
            rejected.append((question, label, predicted, confidence))
        
        if (i + 1) % 20 == 0:
            print(f"Processed {i + 1}/{len(generated_data)}...")

        time.sleep(1)     

    print(f"\nValidated: {len(validated)}")
    print(f"Rejected: {len(rejected)}")

    # Save validated data
    with open("src/validated_data.py", "w") as f:
        f.write("validated_data = [\n")
        for question, label in validated:
            clean = question.replace('"', '\\"')
            f.write(f'    ("{clean}", "{label}"),\n')
        f.write("]\n")

    # Save rejected for review
    with open("src/rejected_data.py", "w") as f:
        f.write("rejected_data = [\n")
        for question, label, predicted, confidence in rejected:
            clean = question.replace('"', '\\"')
            f.write(f'    ("{clean}", "{label}", "{predicted}", "{confidence}"),\n')
        f.write("]\n")

    print("Saved to validated_data.py and rejected_data.py")