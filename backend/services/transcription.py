import whisper
import torch


import os

# Add FFmpeg to PATH aggressively
ffmpeg_path = r"C:\Users\hanud\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0.1-full_build\bin"
os.environ["PATH"] += os.pathsep + ffmpeg_path

class TranscriptionService:
    def __init__(self):
        # Load model on init. Using "base" for balance of speed/accuracy.
        # Options: tiny, base, small, medium, large
        device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Loading Whisper model on {device}...")
        self.model = whisper.load_model("base", device=device)

    def transcribe(self, audio_path: str) -> str:
        """
        Transcribes the audio file at the given path.
        """
        result = self.model.transcribe(audio_path)
        return result["text"]

# Singleton instance
transcription_service = TranscriptionService()
