# imports here
import requests
import json
import datetime
from bs4 import BeautifulSoup

# settings and configuration
SETTINGS = {
    "API_URL": "https://www.aisc.org/jsonexport.aspx",
    "doc_type": "AISC.org",
    "SERIES_PARENT_KEY": "contentLink",
    'NESTED_ID_KEY': 'id',
    "DATE_FIELD_NAMES": [
        "changed",
        "created",
        "saved"
    ]
}

# data fetching and core untilties

def fetch_data(url):
    # Fetches JSON data,
    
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
        
        # the server will send plain text/json.
        return response.json() 
    except Exception as e:
        print(f"Error decoding JSON response: {e}")
        return None
        
    # more exceptions can be added
    # except requests.exceptions.RequestException as e:
    #     print(f"Error fetching data from {url}: {e}")
    #     return None
    # except json.JSONDecodeError as e:
        
    #     print(f"Error decoding JSON response: {e}")
    #     return None
    

def sanitize_html(text):
    # removing html tags if present here
    if isinstance(text, str):
        soup = BeautifulSoup(text, 'html.parser')
        return soup.get_text()
    return text
def convert_to_datetime(key, value):
    # . Store date fields as datetime objects.
    if key in SETTINGS["DATE_FIELD_NAMES"] and isinstance(value, str):
        try:
            return datetime.datetime.fromisoformat(value.replace('Z', '+00:00'))
        except ValueError:
            # Fallback if date conversion fails
            return value
    return value

def get_renamed_key(key, value):
    new_key = key
    
    if key in SETTINGS["DATE_FIELD_NAMES"]:
        new_key += "_date"
    
    # . If a field is a dictionary, add `_obj` suffix to its name
    elif isinstance(value, dict):
        new_key += "_obj"
        
    return new_key

# --- MAIN TRANSFORMATION LOGIC ---

def transform_data_item(item):
    # Transforming a single item into a series of item from the source
    content_link = item.get(SETTINGS["SERIES_PARENT_KEY"])
    if not isinstance(content_link, dict) or SETTINGS["NESTED_ID_KEY"] not in content_link:
        # If the expected nested structure is missing, skip the item
        return None
    # 2. Extracting series ID
    # Assuming 'id' is the series ID key based on the source data structure
    series_id_value = content_link[SETTINGS["NESTED_ID_KEY"]]
    series_id = f"AISC\\{series_id_value}"

    fields = {}
    for key, value in item.items():
        # Exclude the source ID key from the fields dictionary
        if key == SETTINGS["SERIES_PARENT_KEY"]:
            pass

        # Convert date strings to datetime objects
        processed_value = convert_to_datetime(key, value)
        
        # Sanitize HTML tags
        processed_value = sanitize_html(processed_value)

        # Get the new key name with appropriate suffix
        new_key = get_renamed_key(key, processed_value)

        fields[new_key] = processed_value

    # 6. Add static fields
        
        fields["doc_type"] = SETTINGS["doc_type"]
    #  Create the series dictionary
    series_dict = {
        "series_id": series_id,
        "fields": fields
    }

    return series_dict


def process():
    # This function is the main entry point of the script.

    source_data = fetch_data(SETTINGS["API_URL"])

    print(f"Successfully retrieved {len(source_data)} items.")

    # --- NEW DIAGNOSTIC BLOCK ---
    if source_data and len(source_data) > 0:
        first_item = source_data[0]
        series_key = SETTINGS["SERIES_PARENT_KEY"]

        # Print the entire first item to see its keys
        print("\n--- Inspecting First Data Item ---")
        print(first_item)
        print(f"Looking for key: '{series_key}'")
        print("----------------------------------\n")
    # ----------------------------

    
    #  Scraping data
    source_data = fetch_data(SETTINGS["API_URL"])

    if not source_data or not isinstance(source_data, list):
        print("Could not retrieve valid list data. Exiting.")
        return False
    
    print(f"Successfully retrieved {len(source_data)} items.")

    transformed_series = []
    
    #  all items
    for item in source_data:
        series = transform_data_item(item)
        if series:
            transformed_series.append(series)

    # One series per line.
    print("\n--- Transformed Series Output (One Series Per Line) ---", series)
    for series in transformed_series:
        print(series, "this is series")
    print("-------------------------------------------------------")
    
    return True


if __name__ == '__main__':
    process()
