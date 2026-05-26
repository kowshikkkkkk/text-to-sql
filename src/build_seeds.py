from generate_training_data import seed_examples

with open("src/training_data.py", "w") as f:
    f.write("training_data = [\n")
    for intent, examples in seed_examples.items():
        f.write(f"\n    # {intent}\n")
        for ex in examples:
            clean = ex.replace('"', '\\"')
            f.write(f'    ("{clean}", "{intent}"),\n')
    f.write("]\n")

print("Done")