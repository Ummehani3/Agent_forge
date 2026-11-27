
import requests
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.environ.get("GROQ_API_KEY")

url = "https://api.groq.com/openai/v1/models"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

response = requests.get(url, headers=headers)

data = response.json()

for item in data.get("data", []):
    if "text" in item.get("name", "").lower():
        print(item["id"], "| Active:", item.get("active"))
