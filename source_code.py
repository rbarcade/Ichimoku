import csv
from pymongo import MongoClient
import requests
import zipfile
import os
import datetime
from datetime import datetime, timedelta
import pytz
from datetime import datetime, timedelta, timezone
import logging
from typing import Optional, Any


def connect_to_mongo():
    client = MongoClient("mongodb://gagan:India%40123@localhost:27017/?authSource=admin")
    db = client["NSE_Data"]
    return db

def import_csv_to_mongodb(file_path, collection_name):
    db = connect_to_mongo()
    collection = db[collection_name]
    with open(file_path, 'r') as file:
        csv_reader = csv.DictReader(file)
        data = list(csv_reader)
        
         
         
        if data:
            collection.insert_many(data)
            print(f"Imported {len(data)} records into {collection_name} collection.")
        else:
            print("No data found in CSV file.")


def download_bhavcopy(date, file_path):
    file_name = f"BhavCopy_NSE_CM_0_0_0_{date}_F_0000.csv.zip"
    url = f"https://nsearchives.nseindia.com/content/cm/{file_name}"
    print (f"Downloading bhavcopy from {url}")
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3"}
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        with open(file_path+file_name, 'wb') as file:
            file.write(response.content)
        print(f"Downloaded bhavcopy for {date} to {file_path}")
    else: 
        print(f"Failed to download bhavcopy for {date}. Status code: {response.status_code}")
    return file_name


def avg_of_9_days_per_ticker_in_mongodb(
    collection_name: str = "BhavCopy",
    field_name: str = "HghPric",
    ticker_field: str = "TckrSymb",
    *,
    db=None,
    uri: str = "mongodb://localhost:27017",
    db_name: str = "NSE_Data",
    date_field: str = "BizDt",
    days: int = 5,
    convert_strings_to_number: bool = True,
    debug: bool = False,
) -> Optional[list]:
    """Compute average of `field_name` for each `ticker_field` over the last `days` days.

    Returns a list of dicts: [{ticker_field: str, average: float, count: int}, ...]
    """
    db = connect_to_mongo() if db is None else db

    cutoff = datetime.today() - timedelta(days=days)

    pipeline = []
    # Parse the date field if it's stored as string (expected format YYYYMMDD),
    # otherwise keep the existing date value. Result stored in '__date_parsed'.
    pipeline.append(
        {
            "$addFields": {
                "__date_parsed": {
                    "$cond": [
                        {"$eq": [{"$type": f"${date_field}"}, "date"]},
                        f"${date_field}",
                        {
                            "$ifNull": [
                                {
                                    "$dateFromString": {
                                        "dateString": f"${date_field}",
                                        "onError": None,
                                        "onNull": None,
                                    }
                                },
                                {
                                    "$dateFromString": {
                                        "dateString": f"${date_field}",
                                        "format": "%Y%m%d",
                                        "onError": None,
                                        "onNull": None,
                                    }
                                },
                            ]
                        },
                    ]
                }
            }
        }
    )

    # Match using the parsed date
    pipeline.append({"$match": {"__date_parsed": {"$gte": cutoff}}})

    if convert_strings_to_number:
        pipeline.append(
            {
                "$addFields": {
                    "__avg_value": {
                        "$convert": {
                            "input": f"${field_name}",
                            "to": "double",
                            "onError": None,
                            "onNull": None,
                        }
                    }
                }
            }
        )
        avg_expr = "$__avg_value"
    else:
        avg_expr = f"${field_name}"

    pipeline.append(
        {
            "$group": {
                "_id": f"${ticker_field}",
                "averageValue": {"$avg": avg_expr},
                "count": {"$sum": 1},
            }
        }
    )

    pipeline.append({"$project": {ticker_field: "$_id", "averageValue": 1, "count": 1, "_id": 0}})

    if debug:
        print("Aggregation pipeline (per-ticker):", pipeline)

    collection = db[collection_name]
    try:
        result = list(collection.aggregate(pipeline, allowDiskUse=True))
        if not result:
            if debug:
                print("No documents matched the date filter (>= %s)." % cutoff)
            return None

        # Normalize averages to floats and filter out nulls
        out = []
        for r in result:
            avg = r.get("averageValue")
            if avg is None:
                continue
            out.append({ticker_field: r.get(ticker_field), "average": float(avg), "count": int(r.get("count", 0))})

        # Optionally sort by ticker
        out.sort(key=lambda x: x[ticker_field])
        if debug:
            print(f"Computed averages for {len(out)} tickers since {cutoff}.")
        return out
    except Exception as e:
        print("Error running aggregation (per-ticker):", e)
        raise

def extract_zip(zip_path, extract_to):
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)
    print(f"Extracted {zip_path} to {extract_to}") 

            
def download_last_9_days_bhavcopy(file_path, today1):
    from datetime import datetime, timedelta
    date_format = "%Y%m%d"    # The format code matching your stringc
    # Convert the string to a datetime object202
    today = datetime.strptime(today1, date_format)
    for i in range(1):
        date = today - timedelta(days=i)
        date_str = date.strftime(date_format)
        try:
            file_name = download_bhavcopy(date_str, file_path)
            print(file_name)
            extract_zip(file_path + file_name, file_path)
            csv_file_path = file_path + file_name.replace('.zip', '')
            import_csv_to_mongodb(csv_file_path, "BhavCopy")
        except Exception as e:
            print(f"Could not process bhavcopy for date {date_str}: {e}")

def avg_of_9_days_in_mongodb(
    collection_name: str = "BhavCopy",
    field_name: str = "HghPric",
    *,
    db=None,
    uri: str = "mongodb://localhost:27017",
    db_name: str = "NSE_Data",
    date_field: str = "BizDt",
    days: int = 9,
    convert_strings_to_number: bool = True,
    debug: bool = False,

) -> Optional[float]:
    db = connect_to_mongo() if db is None else db

    # 1. Calculate the date "days" ago in UTC (use naive UTC datetime for PyMongo compatibility)
    cutoff = datetime.today() - timedelta(days=days)

    # Build pipeline
    pipeline = []

    # Stage 1: Parse date field (ISO or YYYYMMDD) to '__date_parsed' and filter by cutoff
    pipeline.append(
        {
            "$addFields": {
                "__date_parsed": {
                    "$cond": [
                        {"$eq": [{"$type": f"${date_field}"}, "date"]},
                        f"${date_field}",
                        {
                            "$ifNull": [
                                {"$dateFromString": {"dateString": f"${date_field}", "onError": None, "onNull": None}},
                                {"$dateFromString": {"dateString": f"${date_field}", "format": "%Y%m%d", "onError": None, "onNull": None}},
                            ]
                        },
                    ]
                }
            }
        }
    )

    pipeline.append({"$match": {"__date_parsed": {"$gte": cutoff}}})

    # If user data stores the field as strings and we need to convert, add a conversion stage.
    # We'll add a temporary numeric field `__avg_value` to group on.
    if convert_strings_to_number:
        # Use $convert (MongoDB 4.0+) to convert to double; onError/onNull -> null (will be ignored by $avg)
        pipeline.append(
            {
                "$addFields": {
                    "__avg_value": {
                        "$convert": {
                            "input": f"${field_name}",
                            "to": "double",
                            "onError": None,
                            "onNull": None,
                        }
                    }
                }
            }
        )
        avg_expr = "$__avg_value"
    else:
        avg_expr = f"${field_name}"

    # Stage 2: Group and compute average
    pipeline.append(
        {
            "$group": {
                "_id": None,
                "averageValue": {"$avg": avg_expr},
                "count": {"$sum": 1},
            }
        }
    )

    if debug:
        print("Aggregation pipeline:", pipeline)
    collection = db[collection_name]
    try:
        result = list(collection.aggregate(pipeline, allowDiskUse=True))
        if not result:
            print("No documents matched the date filter (>= %s)." % cutoff)
            return None

        avg = result[0].get("averageValue")
        # avg may be None if all converted values were null/non-numeric
        if avg is None:
            print("Average is null: field may be non-numeric in all matched documents.")
            return None

        # Ensure we return a Python float, not Decimal or similar
        average_value = float(avg)
        print("Average for last %d days (since %s) on %s.%s = %s" % (days, cutoff, collection_name, field_name, average_value))
        return average_value

    except Exception as e:
        print("Error running aggregation:", e)
        raise  # re-raise so caller can see the traceback if desired


def _print_per_ticker_summary(results, limit=20):
    if not results:
        print("No ticker averages to show.")
        return
    print(f"Computed {len(results)} ticker averages. Showing first {min(limit, len(results))}:")
    for r in results[:limit]:
        print(r)
def delete_bhavcopy_files(file_path):
    for file in os.listdir(file_path):
        if file.startswith("BhavCopy_NSE_CM_") and (file.endswith(".zip") or file.endswith(".csv")):
            os.remove(os.path.join(file_path, file))
    print("Deleted old bhavcopy files.")
if __name__ == "__main__":
    # Default run: compute per-ticker 9-day averages, print summary, and exit.
    try:
      #  results = avg_of_9_days_per_ticker_in_mongodb(
       #     collection_name="BhavCopy",
        #    field_name="HghPric",
         #   ticker_field="TckrSymb",
     #       db=None,
     #       uri="mongodb://localhost:27017",
     #       db_name="NSE_Data",
     #       date_field="TradDt",
     #       days=9,
     #       convert_strings_to_number=True,
     #       debug=False,
     #   )
      #  _print_per_ticker_summary(results, limit=20)
        date = input("Enter the date (YYYYMMDD) to download bhavcopy files from NSE: ")
        file_path = "c:\\temp\\"
        download_last_9_days_bhavcopy(file_path, date)
    except Exception as e:
        print("Error during main run:", e)
    