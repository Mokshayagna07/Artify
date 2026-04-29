import requests
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("NVIDIA_API_KEY")

# 2. Test Chat Completion Endpoints for Vision Models
# NVIDIA NIM often uses the standard OpenAI-compatible /v1/chat/completions endpoint
# but necessitates the correct 'model' name.

endpoints = [
    "https://integrate.api.nvidia.com/v1/chat/completions",
    "https://ai.api.nvidia.com/v1/chat/completions", # Common alias
    "https://ai.api.nvidia.com/v1/vlm/nvidia/neva-22b" # Direct endpoint retry
]

models_to_test = [
    "nvidia/neva-22b",
    "meta/llama-3.2-11b-vision-instruct",
    "fuyu-8b"
]

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Accept": "application/json",
    "Content-Type": "application/json"
}

# list models
urls = [
    "https://integrate.api.nvidia.com/v1/models",
    "https://ai.api.nvidia.com/v1/models"
]

print("Listing Models...")

for url in urls:
    try:
        response = requests.get(url, headers=headers, timeout=5)
        print(f"URL: {url} -> {response.status_code}")
        if response.status_code == 200:
            models = response.json()
            # print(models)
            if "data" in models:
                for m in models["data"]:
                    mid = m["id"]
                    if "vision" in mid or "neva" in mid or "fuyu" in mid or "phi" in mid:
                        print(f"   FOUND VISION MODEL: {mid}")
    except Exception as e:
        print(f"   Error: {e}")
