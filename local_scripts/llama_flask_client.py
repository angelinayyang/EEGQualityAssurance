import requests
from datetime import datetime

from urllib.parse import quote, urlencode

text = "This is a string with spaces and special characters like #, &, and ?."

# Encode the entire string, including slashes
encoded_text = quote(text, safe='')

URL = f"http://10.12.18.170:5000?prompt={encoded_text}"

if __name__ == "__main__": 
    t1 = datetime.now()
    response = requests.get(URL).json()
    print("RESPONSE:", response)
    t2 = datetime.now()
    print("TIME DIFFERENCE:", (t2-t1).total_seconds(), "seconds...")