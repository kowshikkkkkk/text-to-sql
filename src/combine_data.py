from all_raw_data import all_raw_data as final_training_data

from collections import Counter
counts = Counter(label for _, label in final_training_data)

print(f"Total examples: {len(final_training_data)}")
print("\nPer intent:")
for intent, count in sorted(counts.items()):
    print(f"  {intent}: {count}")

with open("src/final_training_data.py", "w") as f:
    f.write("final_training_data = [\n")
    for question, label in final_training_data:
        clean = question.replace('"', '\\"')    
        f.write(f'    ("{clean}", "{label}"),\n')
    f.write("]\n")

print("\nSaved to final_training_data.py")