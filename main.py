# imports here
import requests
import json
import datetime
from bs4 import BeautifulSoup


# simplified the logic little bit here settings configuration is bit different than mycode.py

# settings and configuration
SETTINGS = {
    "API_URL": "https://www.aisc.org/jsonexport.aspx",
    "doc_type": "AISC.org",
    "SERIES_ID": "id",
    "changed": datetime.datetime,   # Indicates this field should be datetime
    "created": datetime.datetime,   # Indicates this field should be datetime
    "saved": datetime.datetime 
}

# data fetching and core untilties

def fetch_data(url):
    # Fetches JSON data,
    # added headers to avoid errors
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/100.0.4896.127 Safari/537.36',
        'Accept': 'application/json, text/plain, */*', 
        'Accept-Language': 'en-US,en;q=0.5',
        'Referer': 'https://www.google.com/',
        'DNT': '1', 
        'Connection': 'keep-alive',
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()  
        
        # the server will send plain text/json response.
        return response.json() 

        
    except Exception as e:
        print(f"Error decoding JSON response: {e}")
        return None

    # additional exceptions can be added to avoid production errors------
    # except requests.exceptions.RequestException as e:
    #     print(f"Error fetching data from {url}: {e}")
    #     return None
        
    # except json.JSONDecodeError as e:
    #     # If this still fails,  diagnostic print are here
    #     # print(response.text[:500])
    #     print(f"Error decoding JSON response: {e}")
    #     return None
    

def sanitize_html(text):
    # removing html tags if present here
    if isinstance(text, str):
        soup = BeautifulSoup(text, 'html.parser')
        return soup.get_text()
    return text

def is_date_field(key):
    # Check if a key is a date field in SETTINGS
    return key in SETTINGS and SETTINGS[key] == datetime.datetime

def convert_to_datetime(value):
    # Converts date string to datetime object
    if isinstance(value, str):
        try:
            return datetime.datetime.fromisoformat(value.replace('Z', '+00:00'))
        except ValueError:
            return value
    return value

def process_fields(raw_fields):
    # adding suffixes, convert dates
    processed = {}
    
    # Add static doc_type field first
    processed["doc_type"] = SETTINGS["doc_type"]
    
    # Process each field
    for key, value in raw_fields.items():
        # Skip the ID field as it will be used for series_id
        if key == SETTINGS["SERIES_ID"]:
            continue
        
        # Check if it's a date field - convert and add _date suffix
        if is_date_field(key):
            new_key = f"{key}_date"
            processed[new_key] = convert_to_datetime(value)
        
        # Check if it's a dictionary (nested object) - add _obj suffix
        elif isinstance(value, dict):
            new_key = f"{key}_obj"
            processed[new_key] = value
        
        else:
            processed[key] = sanitize_html(value)
    
    return processed

def create_series_id(item):
    # Create series_id from item data using SETTINGS configuration
    id_key = SETTINGS["SERIES_ID"]
    
    if id_key in item:
        return f"AISC\\{item[id_key]}"
    
    return "AISC\\unknown"

def process_item(item):
    # Processing a single item and  series dictionary
    series = {
        "series_id": create_series_id(item),
        "fields": process_fields(item)
    }
    return series


def main():
    # Main function to scrape and process data
    print("Fetching data from API...")
    raw_data = fetch_data(SETTINGS["API_URL"])
    
    if raw_data is None:
        print("Failed to fetch data")
        return
    
    # Handle different response structures
    if isinstance(raw_data, list):
        items = raw_data
    elif isinstance(raw_data, dict):
        # Try common keys for item lists
        items = raw_data.get('items', raw_data.get('data', raw_data.get('results', [raw_data])))
    else:
        items = [raw_data]
        firstSeries = items[0]
    
    print(f"Processing {len(items)} items...\n   {raw_data[0]}", "----first series___")
    
    # Process and print each item (one per line)
    for item in items:
        series = process_item(item)
        print(series, "here is the reqired output")

if __name__ == "__main__":
    main()
