import whisper
import time

def load_local_whisper_model(model_name: str):
    """
    Loads the weights for the local Whisper model based on its name.
    e.g., 'whisper-tiny' loads the 'tiny' model.
    """
    size = model_name.split("-")[1]
    return whisper.load_model(size)

def transcribe_local_whisper(model_instance, filepath: str):
    """
    Transcribes a local file using a pre-loaded local Whisper model instance
    and returns the cleaned transcript and the latency in milliseconds.
    """
    start_t = time.time()
    res = model_instance.transcribe(filepath)
    latency_ms = (time.time() - start_t) * 1000
    return res["text"].strip(), latency_ms
