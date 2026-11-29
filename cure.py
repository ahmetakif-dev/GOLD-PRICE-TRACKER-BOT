import json
import os
import urllib.request
from datetime import datetime

from dotenv import load_dotenv
load_dotenv()  
url = os.getenv("CURE_API_URL")

def Latest_cure():
    # --- Fetch the "latest cure" data from the API and save it to a JSON file 
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    
        with urllib.request.urlopen(req, timeout = 10) as response:
            data = json.loads(response.read().decode('utf-8'))
            return data["GRA"]["Selling"]
    except Exception as e:
        return None

if __name__ == "__main__":
    Latest_cure()