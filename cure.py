import json
import os
import urllib.request
from dotenv import load_dotenv

load_dotenv()
url = os.getenv("CURE_API_URL")

def Latest_cure():
    if not url:
        print("ERROR: CURE_API_URL environment variable is not set.")
        return None

    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json",
        }
        req = urllib.request.Request(url, headers=headers)

        with urllib.request.urlopen(req, timeout=15) as response:
            data = json.loads(response.read().decode("utf-8"))
            # Anahtar yapisini kontrol et
            if "GRA" in data and "Selling" in data["GRA"]:
                return data["GRA"]["Selling"]
            else:
                print(f"ERROR: Expected key not found. Available keys: {list(data.keys())[:5]}")
                return None
    except Exception as e:
        print(f"API CONNECTION ERROR: {type(e).__name__} - {e}")
        return None

if __name__ == "__main__":
    print(Latest_cure())