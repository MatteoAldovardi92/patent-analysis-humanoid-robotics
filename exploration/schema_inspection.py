
import json
# Replace with the filename/path of your JSON file
with open("exploration/first_100_patents.json", "r", encoding="utf-8") as f:
	data = json.load(f)
	# Inspect the top-level structure
	print(type(data))	
	if isinstance(data, list):
  		print("Number of records:", len(data))
  		first_item = data[0]
	elif isinstance(data, dict):
		print("Keys:", list(data.keys())[:5])
		first_item = next(iter(data.values()))

	print("\nSample record keys/fields:")
	print(list(first_item.keys()) if isinstance(first_item, dict) else
			first_item)
