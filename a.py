import requests
from apikey import API_KEY

url = "https://v3.football.api-sports.io/fixtures?date=2026-07-07"

headers = {
    "x-apisports-key": API_KEY
}

response = requests.get(url, headers=headers)

print(response.status_code)
print(response.json())