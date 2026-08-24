import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.environ.get('GROQ_API_KEY')
url = "https://api.groq.com/openai/v1/models"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

response = requests.get(url, headers=headers)

if response.status_code == 200:
    models = response.json()['data']
    with open('models_list.txt', 'w') as f:
        f.write(f"Total Models: {len(models)}\n")
        for model in models:
            f.write(f"{model['id']}\n")
    print("Models written to models_list.txt")
else:
    print(f"Error: {response.status_code}")
