from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import shutil
import os
import uuid
from services.transcription import transcription_service
from services.summarization import summarization_service

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app = FastAPI(title="Speech Summarizer API")

# Mount frontend
# We will mount the frontend directory to allow serving static files
# But typically we want the root / to serve index.html


class SummarizeRequest(BaseModel):
    text: str
    max_length: int = 150
    min_length: int = 50

@app.get("/")
def read_root():
    return FileResponse("../frontend/index.html")

app.mount("/static", StaticFiles(directory="../frontend"), name="static")


@app.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    # Save uploaded file temporarily
    file_id = str(uuid.uuid4())
    file_extension = file.filename.split(".")[-1]
    temp_file_path = f"temp_{file_id}.{file_extension}"
    
    try:
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Transcribe
        text = transcription_service.transcribe(temp_file_path)
        
        return {"text": text}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Cleanup
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

@app.post("/summarize")
def summarize_text(request: SummarizeRequest):
    try:
        summary = summarization_service.summarize(
            request.text, 
            max_length=request.max_length, 
            min_length=request.min_length
        )
        return {"summary": summary}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/process_audio")
async def process_audio(file: UploadFile = File(...)):
    """
    Transcribes and then summarizes the audio in one go.
    """
    # 1. Transcribe
    transcription_response = await transcribe_audio(file)
    text = transcription_response["text"]
    
    # 2. Summarize
    # Adjust summary length based on transcript length vaguely? 
    # For now use defaults or custom logic.
    summary = summarization_service.summarize(text)
    
    return {
        "text": text,
        "summary": summary
    }
