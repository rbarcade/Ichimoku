from importlib.resources import files
from flask import Flask, render_template, request, send_file, Response
from pymongo import MongoClient
from datetime import datetime, timedelta
import csv
import io
import os
import json
import source_code
from source_code import import_csv_to_mongodb, extract_zip
import requests

app = Flask(__name__)

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "NSE_Data"
COLLECTION = "BhavCopy"


def get_db():
    client = MongoClient(MONGO_URI)
    return client[DB_NAME]


@app.route('/upload', methods=['POST'])
def upload():
    """Handle file uploads (CSV or JSON) and insert into MongoDB.

    Form fields:
    - file: uploaded file (required)
    - collection: optional collection name (default 'uploads')
    """
    if 'file' not in request.files:
        print("No file part in the request.")
    
    collection_name = "BhavCopy"  # Default collection name
    file = request.files['file']
    
    if (file.filename == ''):
        print("No selected file.")
    
    file_name = file.filename
    file_path = "F:\\Reyansh\\Ichimoku\\Bhavcopy\\"
    file.save(file_path+file_name)
    print(f"Downloaded bhavcopy to {file_path + file_name}")
    extract_zip(file_path + file_name, collection_name)
    print(f"Extracted File name {file_path + file_name}")
    import_csv_to_mongodb(file_path + file_name.replace(".zip",""), collection_name)
    return "File uploaded and data inserted into MongoDB."

def fetch_ticker_metrics(symbol: str, date_field='TradDt', field_high='HghPric', field_low='LwPric', field_close='ClsPric', field_open='OpnPric', field_last='LastPric', ticker_field='TckrSymb', interval: int = 1, order: str = 'desc'):
    """Fetch daily metrics for a specific ticker symbol in the last 365 days.

    interval: sample every `interval`-th row (1 = every day, 9 = every 9th day)
    order: 'desc' for newest-first, 'asc' for oldest-first
    """
    if not symbol:
        return None
    
    db = get_db()
    col = db[COLLECTION]

    cutoff_365 = datetime.today() - timedelta(days=365)

    # Fetch all daily records for this symbol in the last 365 days, sorted by date
    pipeline = [
        {"$match": {ticker_field: symbol}},
        {"$addFields": {
            "__date_parsed": {
                "$cond": [
                    {"$eq": [{"$type": f"${date_field}"}, "date"]},
                    f"${date_field}",
                    {"$ifNull": [
                        {"$dateFromString": {"dateString": f"${date_field}", "onError": None, "onNull": None}},
                        {"$dateFromString": {"dateString": f"${date_field}", "format": "%Y%m%d", "onError": None, "onNull": None}}
                    ]}
                ]
            },
            "__high_num": {"$convert": {"input": f"${field_high}", "to": "double", "onError": None, "onNull": None}},
            "__low_num": {"$convert": {"input": f"${field_low}", "to": "double", "onError": None, "onNull": None}},
            "__close_num": {"$convert": {"input": f"${field_close}", "to": "double", "onError": None, "onNull": None}},
            "__open_num": {"$convert": {"input": f"${field_open}", "to": "double", "onError": None, "onNull": None}},
            "__last_num": {"$convert": {"input": f"${field_last}", "to": "double", "onError": None, "onNull": None}},
        }},
        {"$match": {"__date_parsed": {"$gte": cutoff_365}}},
        {"$sort": {"__date_parsed": 1}},
        {"$setWindowFields": {
            "partitionBy": f"${ticker_field}",
            "sortBy": {"__date_parsed": 1},
            "output": {
                "hh9": {"$max": "$__high_num", "window": {"documents": [-8, 0]}},
                "ll9": {"$min": "$__low_num", "window": {"documents": [-8, 0]}},
                "hh26": {"$max": "$__high_num", "window": {"documents": [-25, 0]}},
                "ll26": {"$min": "$__low_num", "window": {"documents": [-25, 0]}},
                "hh52": {"$max": "$__high_num", "window": {"documents": [-51, 0]}},
                "ll52": {"$min": "$__low_num", "window": {"documents": [-51, 0]}}
            }
        }},
        {"$project": {
            "date": "$__date_parsed",
            "high": "$__high_num",
            "low": "$__low_num",
            "close": "$__close_num",
            "open": "$__open_num",
            "last": "$__last_num",
            "hh9": "$hh9",
            "ll9": "$ll9",
            "hh26": "$hh26",
            "ll26": "$ll26",
            "hh52": "$hh52",
            "ll52": "$ll52",
            "_id": 0
        }}
    ]

    records = list(col.aggregate(pipeline, allowDiskUse=True))

    if not records:
        return None

    # Format results as-is (one row per trading day)
    result = []
    a = 1
    for r in records:
        # skip the first 8 trading days so hh9/tenken9 are available for every returned row
        if a <= 8:
            a += 1
            continue
        date_val = r.get('date')

        result.append({
            'date': date_val.strftime('%d-%m-%Y') if date_val else '',
            'high': round(r.get('high'), 2) if r.get('high') is not None else '',
            'low': round(r.get('low'), 2) if r.get('low') is not None else '',
            'close': round(r.get('close'), 2) if r.get('close') is not None else '',
            'open': round(r.get('open'), 2) if r.get('open') is not None else '',
            'last': round(r.get('last'), 2) if r.get('last') is not None else '',
                'hh9': round(r.get('hh9'), 2) if r.get('hh9') is not None else '',
                'll9': round(r.get('ll9'), 2) if r.get('ll9') is not None else '',
                'tenken9': round((r.get('hh9') + r.get('ll9')) / 2, 2) if r.get('hh9') is not None and r.get('ll9') is not None else '',
                'hh26': round(r.get('hh26'), 2) if a > 25 else '',
                'll26': round(r.get('ll26'), 2) if a > 25 else '',
                'tenken26': round((r.get('hh26') + r.get('ll26')) / 2, 2) if a > 25 and r.get('hh26') is not None and r.get('ll26') is not None else '',
                'hh52': round(r.get('hh52'), 2) if a > 51 else '',
                'll52': round(r.get('ll52'), 2) if a > 51 else '',
                'tenken52': round((r.get('hh52') + r.get('ll52')) / 2, 2) if a > 51 and r.get('hh52') is not None and r.get('ll52') is not None else '',
                'nineand26_cross': 'Bullish' if a > 25 and r.get('hh9') is not None and r.get('ll9') is not None and r.get('hh26') is not None and r.get('ll26') is not None and ((r.get('hh9') + r.get('ll9')) / 2) > ((r.get('hh26') + r.get('ll26')) / 2) else ('Bearish' if a > 25 and r.get('hh9') is not None and r.get('ll9') is not None and r.get('hh26') is not None and r.get('ll26') is not None and ((r.get('hh9') + r.get('ll9')) / 2) < ((r.get('hh26') + r.get('ll26')) / 2) else ''),
                'chikou': round(r.get('close'), 2) if a > 21 else '',
                #'pricenine': round(r.get('close') - round((r.get('hh9') + r.get('ll9')),2) / 2,2) if a > 8 else '',
        })
        a += 1
    # apply ordering (default newest first)
    if order == 'desc':
        result = list(reversed(result))

    # sample every Nth row if interval > 1
    try:
        interval = int(interval)
    except Exception:
        interval = 1
    if interval > 1:
        result = result[::interval]

    return result


@app.route('/')
def index():
    symbol = request.args.get('symbol', '').strip()
    # interval: 1 = daily, 9 = every 9th day, etc.
    interval = request.args.get('interval', '1')
    # default to newest-first; checkbox provides 'Oldest first' option
    oldest = request.args.get('oldest') is not None
    if 'oldest' not in request.args:
        oldest = False
    order = 'asc' if oldest else 'desc'

    results = None
    if symbol:
        results = fetch_ticker_metrics(symbol=symbol, interval=interval, order=order)
    return render_template('index.html', results=results, symbol=symbol, interval=int(interval), oldest=oldest)


@app.route('/download')
def download():
    symbol = request.args.get('symbol', '').strip()
    interval = request.args.get('interval', '1')
    # default to newest-first; checkbox provides 'Oldest first' option
    oldest = request.args.get('oldest') is not None
    if 'oldest' not in request.args:
        oldest = False
    order = 'asc' if oldest else 'desc'
    results = fetch_ticker_metrics(symbol=symbol, interval=interval, order=order)

    if not results:
        return "No data found for symbol.", 404

    si = io.StringIO()
    writer = csv.writer(si)
    writer.writerow(['DATE','HIGH','LOW','CLOSE','OPEN','LAST','HH9','LL9','HH26','LL26','HH52','LL52'])
    for r in results:
        writer.writerow([
            r.get('date'), r.get('high'), r.get('low'), r.get('close'), r.get('open'), r.get('last'),
            r.get('hh9'), r.get('ll9'), r.get('hh26'), r.get('ll26'), r.get('hh52'), r.get('ll52')
        ])
    output = Response(si.getvalue(), mimetype='text/csv')
    output.headers['Content-Disposition'] = f'attachment; filename={symbol}_metrics.csv'
    return output


if __name__ == '__main__':
    # Run without Flask auto-reloader to produce clear runtime errors in this environment
    app.run(host='0.0.0.0', port=5000, debug=True)
