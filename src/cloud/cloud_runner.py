import time
import requests

def transcribe_deepgram_api(filepath: str, api_key: str):
    """
    Sends the audio file to Deepgram Nova-2 API with explicit Hindi configuration.
    Returns the transcript and API latency in milliseconds.
    """
    url = "https://api.deepgram.com/v1/listen?model=nova-2&language=hi&smart_format=true"
    headers = {
        "Authorization": f"Token {api_key}",
        "Content-Type": "audio/mp3"
    }
    with open(filepath, "rb") as f:
        data = f.read()
    
    start_time = time.time()
    response = requests.post(url, headers=headers, data=data, timeout=30)
    latency = (time.time() - start_time) * 1000
    
    if response.status_code == 200:
        res_json = response.json()
        transcript = res_json["results"]["channels"][0]["alternatives"][0]["transcript"]
        return transcript, latency
    else:
        raise Exception(f"Deepgram HTTP Error {response.status_code}: {response.text}")

def transcribe_openai_api(filepath: str, api_key: str):
    """
    Sends the audio file to OpenAI Whisper-1 API with explicit Hindi configuration.
    Returns the transcript and API latency in milliseconds.
    """
    url = "https://api.openai.com/v1/audio/transcriptions"
    headers = {
        "Authorization": f"Bearer {api_key}"
    }
    files = {
        "file": ("audio.mp3", open(filepath, "rb"), "audio/mp3"),
    }
    data = {
        "model": "whisper-1",
        "language": "hi"
    }
    
    start_time = time.time()
    response = requests.post(url, headers=headers, files=files, data=data, timeout=30)
    latency = (time.time() - start_time) * 1000
    
    files["file"][1].close()
    
    if response.status_code == 200:
        res_json = response.json()
        return res_json["text"], latency
    else:
        raise Exception(f"OpenAI HTTP Error {response.status_code}: {response.text}")
