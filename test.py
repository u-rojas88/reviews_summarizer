import json

with open("Gift_Cards.jsonl", "r") as f:
    for line in f:
        obj = json.loads(line)
        print(type(obj.get("rating")))
        break
