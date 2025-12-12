from flask import Flask, render_template, request, send_file, Response
from pymongo import MongoClient
from datetime import datetime, timedelta
import csv
import io

app = Flask(__name__)

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "NSE_Data"
COLLECTION = "BhavCopy"


def get_db():
    client = MongoClient(MONGO_URI)
    return client[DB_NAME]


def fetch_ticker_metrics(symbol: str, date_field='TradDt', field_high='HghPric', field_low='LwPric', field_close='ClsPric', field_open='OpnPric', field_last='LastPric', ticker_field='TckrSymb'):
    """Fetch daily metrics for a specific ticker symbol in the last 365 days."""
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
                "hh9": {"$max": "$__high_num", "window": {"range": [-8, 0], "unit": "documents"}},
                "ll9": {"$min": "$__low_num", "window": {"range": [-8, 0], "unit": "documents"}}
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
            "_id": 0
        }}
    ]

    records = list(col.aggregate(pipeline, allowDiskUse=True))

    if not records:
        return None

    # Format results as-is (one row per trading day)
    result = []
    for r in records:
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
        })

    return result


@app.route('/')
def index():
    symbol = request.args.get('symbol', '').strip()
    results = None
    if symbol:
        results = fetch_ticker_metrics(symbol=symbol)
    return render_template('index.html', results=results, symbol=symbol)


@app.route('/download')
def download():
    symbol = request.args.get('symbol', '').strip()
    results = fetch_ticker_metrics(symbol=symbol)

    if not results:
        return "No data found for symbol.", 404

    si = io.StringIO()
    writer = csv.writer(si)
    writer.writerow(['DATE','HIGH','LOW','CLOSE','OPEN','LAST','HH9','LL9'])
    for r in results:
        writer.writerow([r.get('date'), r.get('high'), r.get('low'), r.get('close'), r.get('open'), r.get('last'), r.get('hh9'), r.get('ll9')])
    output = Response(si.getvalue(), mimetype='text/csv')
    output.headers['Content-Disposition'] = f'attachment; filename={symbol}_metrics.csv'
    return output


if __name__ == '__main__':
    # Run without Flask auto-reloader to produce clear runtime errors in this environment
    app.run(host='0.0.0.0', port=5000, debug=False)
