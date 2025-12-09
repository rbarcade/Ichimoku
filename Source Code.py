import csv
from pymongo import MongoClient
import requests
import zipfile
import os
import datetime
from datetime import datetime, timedelta
import pytz

def connect_to_mongo():
    client = MongoClient("mongodb://localhost:27017")
    db = client["NSE_Data"]
    return db
def import_csv_to_mongodb_without_duplication(csv_file_path, collection_name):
    db = connect_to_mongo()
    collection = db[collection_name]
    
    with open(csv_file_path, 'r') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
                collection.update_one(row, {'$set': row}, upsert=True)
    print(f"Imported data from {csv_file_path} into MongoDB collection '{collection_name}' without duplication.")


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

def extract_zip(zip_path, extract_to):
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)
    print(f"Extracted {zip_path} to {extract_to}") 

            
def download_last_9_days_bhavcopy(file_path, today1):
    from datetime import datetime, timedelta
    date_format = "%Y%m%d"    # The format code matching your string
    # Convert the string to a datetime object202
    today = datetime.strptime(today1, date_format)
    for i in range(365):
        date = today - timedelta(days=i)
        date_str = date.strftime("%Y%m%d")
        try:
            file_name = download_bhavcopy(date_str, file_path)
            print(file_name)
            extract_zip(file_path + file_name, file_path)
            csv_file_path = file_path + file_name.replace('.zip', '')
            import_csv_to_mongodb_without_duplication(csv_file_path, "BhavCopy")
        except Exception as e:
            print(f"Could not process bhavcopy for date {date_str}: {e}")

def avg_of_9_days_in_mongodb(collection_name, field_name, avg_field_name):
    db = connect_to_mongo()
    collection = db[collection_name]
    dfn = "TradDt" # The field in your documents that stores the date

    # 1. Calculate the date 9 days ago
    nine_days_ago = datetime.now(pytz.utc) - timedelta(days=9)

    # 2. Define the aggregation pipeline
    pipeline = [
        {
            # Stage 1: Filter documents within the last 9 days
            "$match": {
                dfn: { "$gte": nine_days_ago }
            }
        },
        {
            # Stage 2: Group the filtered documents and calculate the average
            "$group": {
                "_id": None, # Groups all matched documents into a single group
                "averageValue": { "$avg": f"${field_name}" } # Calculates the average of the specified field
            }
        }
    ]

    # 3. Execute the aggregation pipeline
    try:
        # Execute the aggregation pipeline
        results = list(collection.aggregate(pipeline))

        # 4. Process the results
        if results:
            average = results[0]["averageValue"]
            print(f"The average value for the last 9 days is: {average}")
        else:
            print("No documents found for the last 9 days or the collection is empty.")

    except Exception as e:
        print(f"An error occurred: {e}")
        
def delete_bhavcopy_files(file_path):
    for file in os.listdir(file_path):
        if file.startswith("BhavCopy_NSE_CM_") and (file.endswith(".zip") or file.endswith(".csv")):
            os.remove(os.path.join(file_path, file))
    print("Deleted old bhavcopy files.")
    

if __name__ == "__main__":
    try:
        
        date=input("Enter date in YYYYMMDD format: ")
        file_path = "F:\\Reyansh\\Ichimoku\\Bhavcopy\\"
        file_name=download_bhavcopy(date, file_path)
        extract_zip(file_path + file_name, file_path)
        print("Extraction complete.")
        csv_file_path = file_path + file_name.replace('.zip', '')
        a=input("Do you want to download 30 days (1/2): ")
        if a=='1':
            download_last_9_days_bhavcopy(file_path, date)
        else:
            avg_of_9_days_in_mongodb("BhavCopy", "HghPric", "9_Day_Avg_HghPric")
    except Exception as e:
        print(f"{e}")

