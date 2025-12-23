import requests
import numpy as np
import scipy.io.wavfile as wav
import os

BASE_URL = "http://127.0.0.1:8000"

def create_dummy_audio(filename="test.wav"):
    rate = 16000
    # Generate 1 second of silence/noise
    data = np.random.uniform(-0.1, 0.1, rate).astype(np.float32)
    wav.write(filename, rate, data)
    return filename

def test_summarize():
    print("Testing /summarize...")
    text = "This is a long text that needs to be summarized. " * 20
    try:
        response = requests.post(f"{BASE_URL}/summarize", json={"text": text, "max_length": 50, "min_length": 10})
        if response.status_code == 200:
            print("Summarize Success:", response.json())
        else:
            print("Summarize Failed:", response.text)
    except Exception as e:
        print("Summarize Error:", e)

def test_transcribe():
    print("Testing /transcribe...")
    filename = create_dummy_audio()
    try:
        with open(filename, "rb") as f:
            files = {"file": (filename, f, "audio/wav")}
            response = requests.post(f"{BASE_URL}/transcribe", files=files)
            
        if response.status_code == 200:
            print("Transcribe Success:", response.json())
        else:
            print("Transcribe Failed:", response.text)
            
    except Exception as e:
        print("Transcribe Error:", e)
    finally:
        if os.path.exists(filename):
            os.remove(filename)

if __name__ == "__main__":
    test_summarize()
    test_transcribe()

    # Check FFmpeg visibility
    import shutil
    print(f"FFmpeg path: {shutil.which('ffmpeg')}")
    
    # Simple subprocess check
    import subprocess
    try:
        subprocess.run(["ffmpeg", "-version"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print("FFmpeg execution: SUCCESS")
    except Exception as e:
        print(f"FFmpeg execution: FAILED ({e})")
