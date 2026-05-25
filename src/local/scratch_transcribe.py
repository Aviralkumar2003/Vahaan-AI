import os
import sys

ffmpeg_path = os.path.abspath("bin/ffmpeg")
os.environ["PATH"] = ffmpeg_path + os.pathsep + os.environ["PATH"]

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

import json
import time
import whisper

audio_dir = "data/audio"
audio_files = [f for f in os.listdir(audio_dir) if f.endswith(".mp3")]

print(f"Found {len(audio_files)} audio files in '{audio_dir}'.")

print("Loading Whisper 'base' model...")
model = whisper.load_model("base")
print("Model loaded successfully.")

drafts = {}

for i, filename in enumerate(sorted(audio_files)):
    filepath = os.path.join(audio_dir, filename)
    print(f"\n[{i+1}/{len(audio_files)}] Transcribing {filename}...")
    start_time = time.time()
    
    result = model.transcribe(filepath)
    
    elapsed = time.time() - start_time
    text = result['text'].strip()
    detected_lang = result.get("language", "unknown")
    print(f"  Detected Language: {detected_lang}")
    print(f"  Text: \"{text}\"")
    print(f"  Latency: {elapsed:.2f} seconds")
    
    drafts[filename] = {
        "text": text,
        "detected_language": detected_lang,
        "latency_sec": elapsed
    }

output_path = "data/drafts/draft_transcripts.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(drafts, f, ensure_ascii=False, indent=2)

print(f"\nAll transcriptions completed. Saved drafts to {output_path}")
