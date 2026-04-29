import os
import io
import base64
import cv2
import numpy as np
import uvicorn
from PIL import Image

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import torch
from diffusers import StableDiffusionPipeline, StableDiffusionControlNetPipeline, ControlNetModel, UniPCMultistepScheduler
from rembg import remove as remove_bg

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- MODEL LOADING (Unified) ---
print("\n⏳ Initializing Unified AI Engine...")
try:
    if torch.cuda.is_available():
        device = "cuda"
        dtype = torch.float16
        print("✅ GPU Detected (Fast Mode)")
    else:
        device = "cpu"
        dtype = torch.float32
        print("⚠️ No GPU Detected. Running in Slow Mode (This will take a few minutes per image)...")

    # A. Base Model (SD 1.5) - For Text-to-Image
    model_id = "runwayml/stable-diffusion-v1-5"

    print("   -> Loading Generator (Text-to-Image)...")
    txt2img_pipe = StableDiffusionPipeline.from_pretrained(
        model_id,
        torch_dtype=dtype,
        safety_checker=None
    ).to(device)
    txt2img_pipe.scheduler = UniPCMultistepScheduler.from_config(txt2img_pipe.scheduler.config)

    # B. ControlNet Model - For Style Transfer
    print("   -> Loading Transformer (Style Transfer)...")
    controlnet = ControlNetModel.from_pretrained(
        "lllyasviel/sd-controlnet-canny",
        torch_dtype=dtype
    ).to(device)

    # C. Combined Pipeline - Reusing components to save RAM
    style_pipe = StableDiffusionControlNetPipeline(
        vae=txt2img_pipe.vae,
        text_encoder=txt2img_pipe.text_encoder,
        tokenizer=txt2img_pipe.tokenizer,
        unet=txt2img_pipe.unet,
        scheduler=txt2img_pipe.scheduler,
        safety_checker=None,
        feature_extractor=txt2img_pipe.feature_extractor,
        controlnet=controlnet
    ).to(device)

    # Optimize
    if device == "cuda":
        txt2img_pipe.enable_model_cpu_offload()
        # style_pipe automatically benefits because they share components

    print("✅ Unified Pipeline Ready.")

except Exception as e:
    print(f"❌ Error loading models: {e}")
    txt2img_pipe = None
    style_pipe = None

# --- UTILITIES ---
def decode_base64_image(base64_string):
    # Strip any potential data headers from the frontend (e.g., "data:image/png;base64,")
    if "," in base64_string:
        base64_string = base64_string.split(",")[1]
    image_data = base64.b64decode(base64_string)
    return Image.open(io.BytesIO(image_data)).convert("RGB")

def encode_image_base64(image):
    buffered = io.BytesIO()
    image.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode("utf-8")

def get_canny_edges(image):
    image_arr = np.array(image)
    image_arr = cv2.Canny(image_arr, 100, 200)
    image_arr = image_arr[:, :, None]
    image_arr = np.concatenate([image_arr, image_arr, image_arr], axis=2)
    return Image.fromarray(image_arr)

# --- ENDPOINTS ---

class GenerateRequest(BaseModel):
    prompt: str
    style: str = "Anime"
    aspectRatio: str = "1:1"
    negativePrompt: str = ""
    guidanceScale: float = 7.5
    numImages: int = 1
    numInferenceSteps: int = 30

class StyleRequest(BaseModel):
    image: str
    style: str
    prompt: str = ""
    strength: float = 0.5

@app.get("/")
def read_root():
    return {"status": "Artify Unified Backend Ready"}

# Endpoint 1: Generator
@app.post("/generate")
def generate_image(req: GenerateRequest):
    print(f"🎨 Generating: {req.prompt}")
    try:
        if txt2img_pipe is None: raise Exception("Model not loaded")

        style_part = req.style if req.style != "None" else ""
        if style_part == "None": style_part = ""
        full_prompt = f"{req.prompt}, {style_part}, best quality" if style_part else f"{req.prompt}, best quality"

        h, w = 512, 512
        if hasattr(req, 'aspectRatio'):
            if req.aspectRatio == "3:4": w, h = 384, 512
            elif req.aspectRatio == "16:9": w, h = 512, 288
        w, h = (w // 8) * 8, (h // 8) * 8

        steps = getattr(req, 'numInferenceSteps', 30)
        if device == "cpu" and steps > 20: steps = 20

        image = txt2img_pipe(
            full_prompt,
            negative_prompt=getattr(req, 'negativePrompt', ""),
            height=h, width=w,
            num_inference_steps=steps,
            guidance_scale=getattr(req, 'guidanceScale', 7.5)
        ).images[0]

        return {"image_url": f"data:image/png;base64,{encode_image_base64(image)}"}
    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Endpoint 2: Style Transfer
@app.post("/style-transfer")
def style_transfer(req: StyleRequest):
    print(f"🎨 Restyling: {req.style}")
    try:
        input_image = decode_base64_image(req.image)

        if req.style.lower() in ["remove background", "remove bg", "transparent"]:
            print("✂️ Removing Background...")
            output_image = remove_bg(input_image)
            return {"image_url": f"data:image/png;base64,{encode_image_base64(output_image)}"}

        if style_pipe is None: raise Exception("Model not loaded")

        styles_map = {
            "oil painting": "oil painting style, thick brushstrokes, textures, vincent van gogh style, masterpiece",
            "sketch": "pencil sketch, charcoal drawing, rough lines, black and white, artistic sketch",
            "anime": "anime style, studio ghibli, vibrant colors, cel shading, high quality",
            "neon": "neon style, cyberpunk, glowing lights, synthwave, dark background",
            "watercolor": "watercolor painting, splashing colors, soft edges, artistic",
            "3d render": "3d render, blender, octane render, high poly, detailed"
        }

        base_prompt = styles_map.get(req.style.lower(), req.style)
        full_prompt = f"{base_prompt}, {req.prompt}, best quality"

        w, h = input_image.size
        if max(w, h) > 1024:
            ratio = 1024 / max(w, h)
            input_image = input_image.resize((int(w * ratio), int(h * ratio)))

        canny_image = get_canny_edges(input_image)

        output_image = style_pipe(
            full_prompt,
            image=canny_image,
            num_inference_steps=25,
            guidance_scale=8.0,
            controlnet_conditioning_scale=1.0,
            negative_prompt="longbody, lowres, bad anatomy, bad hands, missing fingers, extra digit, fewer digits, cropped, worst quality, low quality"
        ).images[0]

        return {"image_url": f"data:image/png;base64,{encode_image_base64(output_image)}"}

    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# --- START SERVER ---
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
