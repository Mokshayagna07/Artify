import requests
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("NVIDIA_API_KEY")

endpoints = [
    "https://ai.api.nvidia.com/v1/genai/stabilityai/sdxl-turbo",
    "https://ai.api.nvidia.com/v1/genai/stabilityai/stable-diffusion-3-5-large",
    "https://ai.api.nvidia.com/v1/genai/stabilityai/stable-diffusion-3-medium",
    "https://ai.api.nvidia.com/v1/genai/stabilityai/stable-diffusion-2-1",
    "https://ai.api.nvidia.com/v1/genai/stabilityai/stable-diffusion-xl"
]

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Accept": "application/json"
}

print(f"Testing {len(endpoints)} endpoints with Key: {API_KEY[:5]}...")

for url in endpoints:
    try:
        response = requests.post(url, headers=headers, json={"text_prompts": [{"text": "test", "weight": 1}]}, timeout=10)
        print(f"URL: {url.split('/')[-1]} -> STATUS: {response.status_code}")
        if response.status_code == 422:
            print(f"   ERR: {response.text[:100]}")
    except Exception as e:
        print(f"URL: {url.split('/')[-1]} -> ERR: {e}")
