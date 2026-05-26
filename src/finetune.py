import os
from datasets import load_dataset
from transformers import T5ForConditionalGeneration, T5Tokenizer, TrainingArguments, Trainer, pipeline

print("Loading Spider dataset...")
dataset = load_dataset("xlangai/spider")

def format_input(example):
    input_text = f"translate English to SQL: {example['question']} | database: {example['db_id']}"
    return {"input_text": input_text, "target_text": example['query']}

train_data = dataset['train'].map(format_input)
val_data = dataset['validation'].map(format_input)

print("Loading T5-small...")
model_name = "t5-small"
tokenizer = T5Tokenizer.from_pretrained(model_name)
model = T5ForConditionalGeneration.from_pretrained(model_name)

def tokenize(batch):
    inputs = tokenizer(batch['input_text'], max_length=256, padding='max_length', truncation=True)
    targets = tokenizer(batch['target_text'], max_length=128, padding='max_length', truncation=True)
    inputs['labels'] = targets['input_ids']
    return inputs

print("Tokenizing...")
train_tokenized = train_data.map(tokenize, batched=True, batch_size=32)
val_tokenized = val_data.map(tokenize, batched=True, batch_size=32)

train_tokenized.set_format(type='torch', columns=['input_ids', 'attention_mask', 'labels'])
val_tokenized.set_format(type='torch', columns=['input_ids', 'attention_mask', 'labels'])

train_small = train_tokenized.select(range(1000))
val_small = val_tokenized.select(range(200))

if os.path.exists("models/t5-text-to-sql-final"):
    print("Model already exists, skipping training...")
else:
    training_args = TrainingArguments(
        output_dir="models/t5-text-to-sql",
        num_train_epochs=3,
        per_device_train_batch_size=8,
        per_device_eval_batch_size=8,
        warmup_steps=50,
        weight_decay=0.01,
        logging_steps=50,
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        fp16=False
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_small,
        eval_dataset=val_small,
    )

    print("Starting training...")
    trainer.train()
    model.save_pretrained("models/t5-text-to-sql-final")
    tokenizer.save_pretrained("models/t5-text-to-sql-final")
    print("Model saved.")

print("\nTesting fine-tuned model...")
from transformers import T5ForConditionalGeneration, T5Tokenizer
import torch

test_model = T5ForConditionalGeneration.from_pretrained("models/t5-text-to-sql-final")
test_tokenizer = T5Tokenizer.from_pretrained("models/t5-text-to-sql-final")

test_questions = [
    "translate English to SQL: How many customers do we have | database: customers",
    "translate English to SQL: Get top 5 products by price | database: products",
    "translate English to SQL: How many orders were placed today | database: orders"
]

for q in test_questions:
    inputs = test_tokenizer(q, return_tensors="pt", max_length=256, truncation=True)
    outputs = test_model.generate(inputs['input_ids'], max_length=128)
    sql = test_tokenizer.decode(outputs[0], skip_special_tokens=True)
    print(f"\nInput : {q}")
    print(f"Output: {sql}")