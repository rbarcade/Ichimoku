from pymongo import MongoClient
import json

client = MongoClient('mongodb://localhost:27017')
db = client['NSE_Data']
col = db['BhavCopy']

count = col.count_documents({})
print(f"Document count in BhavCopy: {count}")

cursor = col.find().limit(10)
for i, doc in enumerate(cursor, start=1):
    print('-' * 40)
    print(f"Document #{i}")
    # Print selected fields and types
    keys = list(doc.keys())
    print("Keys:", keys)
    for field in ['TckrSymb', 'HghPric', 'TradDt', 'BizDt']:
        val = doc.get(field, None)
        print(f"  {field}: {repr(val)} (type: {type(val)})")
    # Also dump full doc as JSON-safe (convert ObjectId)
    try:
        def convert(o):
            try:
                return str(o)
            except Exception:
                return None
        print("Full doc (truncated):", json.dumps({k: convert(v) for k, v in doc.items()}, ensure_ascii=False)[:1000])
    except Exception as e:
        print("Error dumping doc:", e)

# Check how many docs have TradDt or BizDt present
print('-' * 40)
count_trad = col.count_documents({"TradDt": {"$exists": True, "$ne": None}})
count_biz = col.count_documents({"BizDt": {"$exists": True, "$ne": None}})
print(f"Documents with TradDt present: {count_trad}")
print(f"Documents with BizDt present: {count_biz}")

# Show distinct types for TradDt and BizDt samples
from collections import Counter

def sample_field_types(field, sample_size=100):
    types = Counter()
    for doc in col.find({field: {"$exists": True}}).limit(sample_size):
        v = doc.get(field)
        types[type(v).__name__] += 1
    return types

print('TradDt sample types:', sample_field_types('TradDt'))
print('BizDt sample types:', sample_field_types('BizDt'))
print('HghPric sample types:', sample_field_types('HghPric'))
