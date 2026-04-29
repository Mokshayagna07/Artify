# Artify: AI-Powered Image Generation & Style Transfer

Artify is a modern, full-stack web application that allows users to generate, transform, and manipulate images using cutting-edge AI models. It features text-to-image generation, structural style transfer (image-to-image), automated image analysis, and local background removal.

## 🚀 Key Features

- **Text-to-Image Generation**: Generate high-quality images from text descriptions with various artistic styles (Anime, Realistic, Cyberpunk, Pixel Art, etc.).
- **Smart Style Transfer**: Upload an existing image and apply a new style to it. The system automatically analyzes the image subject using Vision AI to preserve the core structure while applying the new aesthetic.
- **Local Background Removal**: Remove backgrounds from any image securely and quickly without relying on external APIs.

---

## 🏗️ Architecture & Tech Stack

### Frontend
The frontend is designed for speed and responsiveness, providing an intuitive interface for image manipulation.
- **Framework**: React.js
- **Build Tool**: Vite (for rapid HMR and optimized builds)
- **Routing**: React Router
- **Styling**: Modern CSS / Tailwind (Responsive Design)

### Backend
The backend acts as the AI orchestration layer, combining local processing with cloud GPU APIs.
- **Framework**: FastAPI (Python)
- **Server**: Uvicorn
- **Local Processing**: 
  - `rembg` (Background removal using local CPU/GPU)
  - `Pillow` / `io` (Image processing and byte-stream encoding)
- **Cloud Processing (API Integration)**: NVIDIA NIM (NVIDIA Inference Microservices)

---

## 🔌 Integrations & AI Models

Artify relies on a hybrid approach—processing simpler tasks locally and outsourcing heavy generative tasks to NVIDIA's cloud APIs.

1. **Vision Inference (Image Analysis)**
   - **Models Used**: Meta's `llama-3.2-11b-vision-instruct` (Primary) & `nvidia/neva-22b` (Fallback).
   - **Purpose**: Before performing a style transfer, the backend queries these vision models to understand the subject of the user's uploaded image (e.g., "A horse in a field"). This allows the generative models to maintain the subject's structure and identity accurately.

2. **Image-to-Image Generation (Style Transfer)**
   - **Models Used**: Stability AI's `stable-diffusion-3-medium` (Img2Img).
   - **Parameters**: Utilizes a low `strength` parameter (~0.35) combined with the Vision API's dynamic prompts to ensure the output resembles the original image structure but adopts the new artistic style.

3. **Text-to-Image Generation**
   - **Models Used**: Stability AI's `stable-diffusion-xl` (SDXL).
   - **Purpose**: To generate highly detailed images entirely from scratch based on text prompts and predefined style modifiers.

4. **Background Removal (Local)**
   - **Library**: `rembg` (Uses U-2-Net architecture under the hood).
   - **Purpose**: Runs entirely locally on the server to strip backgrounds from uploaded images instantly.

---

## ⚙️ Local Setup & Installation

To run Artify on your local machine, you will need to start both the Frontend and the Backend servers.

### 1. Prerequisites
- **Node.js**: v16 or higher (for the frontend)
- **Python**: v3.10+ (for the backend)
- **NVIDIA API Key**: You will need an API key from NVIDIA to use the remote inference models.

### 2. General Setup
Create a `.env` file in the root backend directory (or where your environment variables are configured) and add your NVIDIA API key:
```env
NVIDIA_API_KEY=your_nvidia_api_key_here
```

### 3. Backend Setup
Open a terminal window and navigate to the backend directory:
```bash
cd backend
```

Install the required Python dependencies:
> **Note:** If you are using Python 3.13+, ensure your `requirements.txt` specifies `numpy` instead of `numpy<2.0` to avoid build compilation errors.
```bash
pip install -r requirements.txt
```

Start the FastAPI server:
```bash
python main.py
```
*(The backend will run on `http://localhost:8000`)*

### 4. Frontend Setup
Open a **new** terminal window and navigate to the root directory of the project:
```bash
# Ensure you are in the Artify-master directory
npm install
```

Start the Vite development server:
```bash
npm run dev
```
*(The frontend will typically run on `http://localhost:5173`)*

---

## 🗄️ Datasets & Sources
While Artify itself does not train models directly, it heavily relies on foundational models pre-trained on massive open-source datasets:
- **Stable Diffusion (3 Medium & XL)**: Trained by Stability AI on subsets of the LAION dataset.
- **Llama 3.2 Vision**: Developed by Meta, trained on massive multimodal text-image datasets.
- **U-2-Net (Rembg)**: Originally trained on the DUTS dataset (comprising thousands of images with ground-truth segmentation masks) for salient object detection.

---
*Developed with modern AI APIs and React.*
