import requests
import os
import base64
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("NVIDIA_API_KEY")

# Small 1x1 Red Dot Base64
BASE64_IMG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="

endpoints = [
    # 1. Chat Completions (Standard)
    ("https://integrate.api.nvidia.com/v1/chat/completions", "nvidia/neva-22b"),
    ("https://integrate.api.nvidia.com/v1/chat/completions", "meta/llama-3.2-11b-vision-instruct"),
    ("https://ai.api.nvidia.com/v1/chat/completions", "nvidia/neva-22b"),
    
    # 2. GenAI Invoke (NIM Specific)
    ("https://ai.api.nvidia.com/v1/vlm/nvidia/neva-22b", "nvidia/neva-22b"),
    ("https://ai.api.nvidia.com/v1/genai/nvidia/neva-22b", "nvidia/neva-22b")
]

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Accept": "application/json",
    "Content-Type": "application/json"
}

print(f"Testing Vision API with Key: {API_KEY[:5]}...")

for url, model in endpoints:
    print(f"\n--- Testing {url} ({model}) ---")
    
    # Payload Construction
    if "chat/completions" in url:
        payload = {
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": f'What is in this image? <img src="data:image/png;base64,{BASE64_IMG}" />'
                }
            ],
            "max_tokens": 10,
            "stream": False
        }
    else:
        # Invoke style
        payload = {
            "messages": [
                {
                    "role": "user",
                    "content": f'What is in this image? <img src="data:image/png;base64,{BASE64_IMG}" />'
                }
            ],
            "max_tokens": 10,
            "stream": False
        }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        print(f"STATUS: {response.status_code}")
        if response.status_code == 200:
            print(f"✅ SUCCESS! Response: {response.json()}")
            break # Found one!
        else:
            print(f"❌ FAILED. Response: {response.text[:200]}")
            
    except Exception as e:
        print(f"⚠️ EXCEPTION: {e}")
