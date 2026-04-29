import requests
import os
import base64
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("NVIDIA_API_KEY")

if not API_KEY:
    print("❌ No API Key found.")
    exit()

# Create a small dummy image (1x1 pixel black)
dummy_img = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="

endpoints = [
    {
        "name": "SD 3.5 Medium (Stability Format)",
        "url": "https://ai.api.nvidia.com/v1/genai/stabilityai/stable-diffusion-3.5-medium",
        "payload": {
            "text_prompts": [{"text": "cat", "weight": 1}],
            "init_image": dummy_img,
            "cfg_scale": 5, "seed": 0, "steps": 25
        }
    },
    {
        "name": "SD 3.5 Medium (NIM/OpenAI Format?)",
        "url": "https://ai.api.nvidia.com/v1/genai/stabilityai/stable-diffusion-3.5-medium",
        "payload": {
            "prompt": "cat",
            "image": dummy_img,
            "strength": 0.5
        }
    },
    {
        "name": "SDXL Turbo (Stability Format)",
        "url": "https://ai.api.nvidia.com/v1/genai/stabilityai/sdxl-turbo",
        "payload": {
            "text_prompts": [{"text": "cat", "weight": 1}],
            "init_image": dummy_img,
            "seed": 0, "steps": 2
        }
    },
     {
        "name": "SDXL (Stability Format)",
        "url": "https://ai.api.nvidia.com/v1/genai/stabilityai/stable-diffusion-xl",
        "payload": {
            "text_prompts": [{"text": "cat", "weight": 1}],
            "init_image": dummy_img,
            "cfg_scale": 5, "seed": 0, "steps": 25
        }
    }
]

print(f"🔑 Testing Key: {API_KEY[:10]}...")

for ep in endpoints:
    print(f"\n🧪 Testing: {ep['name']}")
    try:
        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
        response = requests.post(ep['url'], headers=headers, json=ep['payload'], timeout=10)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("✅ SUCCEEDED!")
            # print(response.json().keys())
        else:
            print(f"❌ FAILED: {response.text[:200]}")
    except Exception as e:
        print(f"⚠️ Exception: {e}")
