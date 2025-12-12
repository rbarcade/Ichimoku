import importlib.util
import os
import csv

module_path = r"f:\Reyansh\Ichimoku\Source Code.py"
spec = importlib.util.spec_from_file_location("source_code", module_path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

# Call the per-ticker average function
res = mod.avg_of_9_days_per_ticker_in_mongodb(
    collection_name="BhavCopy",
    field_name="HghPric",
    ticker_field="TckrSymb",
    db=None,
    uri="mongodb://localhost:27017",
    db_name="NSE_Data",
    date_field="TradDt",
    days=9,
    convert_strings_to_number=True,
    debug=True,
)

if res is None:
    print("No results returned (no matching documents or all values null).")
    raise SystemExit(0)

out_path = os.path.join(os.path.dirname(module_path), "avg_9day_per_ticker.csv")
with open(out_path, "w", newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=["TckrSymb", "average", "count"])
    writer.writeheader()
    for r in res:
        writer.writerow({"TckrSymb": r.get("TckrSymb"), "average": r.get("average"), "count": r.get("count")})

print(f"Wrote {len(res)} ticker averages to {out_path}")
# Print first 20 results for quick inspection
for row in res[:999999999]:
    print(row)
