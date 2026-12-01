import requests

url = "https://api.raporty.pse.pl/api/his-wlk-cal"
headers = {
    "Accept": "application/json",
    "User-Agent": "Mozilla/5.0"
}
try:
    response = requests.get(url, headers=headers)
    print("Connection Status:", response.status_code)
except requests.RequestException:
    print("No Connection")

if response.status_code == 200:
    data = response.json()
    rows = data.get("value", [])
    print(f"Rows ammount: {len(rows)}")
    
    if rows:
        print("Collumns: ", list(rows[0].keys()))

    else:
        print("Error: ", response.text) 