# Text-to-SQL System

A production-grade Natural Language to SQL pipeline built from classical NLP techniques to LLM integration, fine-tuning, and RLHF feedback collection.

## Project Overview

Converts natural language questions into executable SQL queries using a multi-layer pipeline that combines rule-based NLP, machine learning, and large language models.

**Example:**
Input : "Get top 5 products by revenue"
Output: SELECT p.name, SUM(oi.quantity * p.price) AS revenue
FROM products p
JOIN order_items oi ON p.id = oi.product_id
GROUP BY p.id ORDER BY revenue DESC LIMIT 5

## Pipeline Architecture
Question
↓
Tokenization + Stopword Removal (NLTK)
↓
Intent Classification (Logistic Regression, 89% accuracy)
↓
TF-IDF Table Selector (dynamic schema injection)
↓
SQL Generation (LLaMA 3.1 via Groq API)
↓
Intent Validation (rule-based + LLM fallback)
↓
SQL Execution (SQLite)
↓
Reward Scoring (RLHF feedback model)
↓
Result + Human Feedback Collection

## Tech Stack

| Component | Technology |
|---|---|
| Classical NLP | NLTK, TF-IDF, Logistic Regression |
| LLM | LLaMA 3.1 8B via Groq API |
| Fine-tuning | T5-small on Spider dataset |
| Database | SQLite |
| Reward Model | Logistic Regression on human feedback |
| Backend | Python |

## Key Features

- **Intent Classification** — Trained LR classifier on 399 labeled examples across 10 SQL intent types
- **Dynamic Schema Injection** — TF-IDF selects only relevant tables per query, reducing prompt size
- **Validation Layer** — Rule-based SQL validator with LLM fallback for auto-correction
- **Retry Logic** — Automatic error recovery with context-aware LLM retry
- **Fine-tuning** — T5-small fine-tuned on Spider benchmark dataset
- **RLHF Foundation** — Human feedback collection and reward model training pipeline

## Project Structure
text-to-sql/
├── src/
│   ├── main.py              # Main pipeline + CLI
│   ├── nlp_processor.py     # Tokenization + intent classification
│   ├── table_selector.py    # TF-IDF table selection
│   ├── validator.py         # SQL validation + rule-based fix
│   ├── database.py          # SQLite connection + setup
│   ├── feedback.py          # RLHF feedback collection
│   ├── reward_model.py      # Reward model training
│   ├── finetune.py          # T5 fine-tuning on Spider
│   ├── evaluate.py          # T5 vs Groq baseline comparison
│   └── intent_classifier.py # LR classifier training
├── data/
│   ├── database.db          # SQLite database
│   └── feedback.json        # Human feedback logs
├── models/
│   ├── classifier.pkl       # Trained intent classifier
│   ├── reward_model.pkl     # Trained reward model
│   └── t5-text-to-sql-final/ # Fine-tuned T5 model
└── README.md

## Results

| Model | Approach | SQL Accuracy |
|---|---|---|
| T5-small (1000 examples) | Fine-tuned | ~20% |
| LLaMA 3.1 8B | Zero-shot prompting | ~85% |
| LLaMA 3.1 8B | Schema-aware prompting | ~95% |

## What I Learned

- Rule-based NLP works for simple cases but breaks on synonyms and context
- TF-IDF table selection requires rich domain descriptions to handle vocabulary mismatch
- LLM non-determinism requires explicit rules and temperature=0 for consistent output
- Fine-tuning small models on limited data shows the importance of data quality and compute
- RLHF requires hundreds of feedback examples before the reward model becomes meaningful

## Setup

```bash
git clone <repo>
cd text-to-sql
python -m venv venv
source venv/Scripts/activate
pip install openai python-dotenv nltk scikit-learn transformers datasets torch accelerate
```

Add your Groq API key to `.env`:
GROK_API_KEY=your_key_here

Run:
```bash
python src/database.py  # Setup database
python src/main.py      # Start CLI
```