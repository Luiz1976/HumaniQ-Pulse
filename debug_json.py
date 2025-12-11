import json
import glob
import os

print("Checking JSON files in storage/...")
for f in glob.glob('storage/*.json'):
    try:
        if os.path.getsize(f) == 0:
            print(f"{f}: EMPTY")
            continue
        with open(f, 'r', encoding='utf-8') as file:
            json.load(file)
        print(f"{f}: OK")
    except Exception as e:
        print(f"{f}: ERROR - {str(e)}")
