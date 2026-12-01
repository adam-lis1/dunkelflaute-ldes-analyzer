import requests
import sys

url = "https://api.raporty.pse.pl/api/his-wlk-cal"
headers = {
    "Accept": "application/json",
    "User-Agent": "Mozilla/5.0"
}
try:
    response = requests.get(url, headers=headers,timeout=15)
    print("Connection Status:", response.status_code)
except requests.RequestException as e:
    sys.exit(f"No Connection: {e}")

if response.status_code == 200:
    data = response.json()
    rows = data.get("value", [])
    print(f"Rows ammount: {len(rows)}")
    
    if rows:
        print("Columns: ", list(rows[0].keys()))
    else:
        print("No rows returned for this query.")

else:
    print("Error: ",response.status_code,  response.text) 