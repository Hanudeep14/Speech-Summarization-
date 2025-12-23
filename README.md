# Speech Summarization App

A premium Speech-to-Text and Summarization application using OpenAI Whisper and Facebook BART.

## Prerequisites

- Python 3.8+
- RAM: 8GB+ (Recommended)
- Internet connection (for initial model download)

## Setup

1. **Backend Setup**
   The backend dependencies are large (Torch, Transformers). Ensure they are installed:
   ```bash
   cd backend
   python -m venv venv
   .\venv\Scripts\activete
   pip install -r requirements.txt
   ```

2. **Running the App**
   
   **Option A: One-Click Start (Recommended)**
   Double-click `start_app.bat` in the root folder.

   **Option B: Manual Start**
   ```bash
   cd backend
   .\venv\Scripts\activate
   python -m uvicorn main:app --reload
   ```

3. **Accessing the UI**
   Open your browser to: http://127.0.0.1:8000/

## Features

- **Transcription**: Uses `openai-whisper` (Base model) to convert speech to text.
- **Summarization**: Uses `facebook/bart-large-cnn` to summarize long text.
- **Frontend**: A beautiful, dark-mode, glassmorphism UI served directly by FastAPI.

## Troubleshooting

- **Model Download**: The first time you run a transcription or summarization, the system will download the models from HuggingFace/OpenAI. This can take several minutes depending on your internet speed.
- **FFmpeg**: If you encounter errors related to audio processing, ensure FFmpeg is installed and added to your system PATH.
