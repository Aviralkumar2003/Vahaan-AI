import os
import sys
import subprocess

ffmpeg_path = os.path.abspath("bin/ffmpeg")
os.environ["PATH"] = ffmpeg_path + os.pathsep + os.environ["PATH"]

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

import speech_recognition as sr

audio_dir = "data/audio"
audio_files = [f for f in os.listdir(audio_dir) if f.endswith(".mp3")]

r = sr.Recognizer()

print(f"Found {len(audio_files)} audio files. Starting keyless Google Speech ASR...")

results = {}

os.makedirs("tmp", exist_ok=True)

for i, filename in enumerate(sorted(audio_files)):
    mp3_path = os.path.join(audio_dir, filename)
    wav_path = os.path.join("tmp", filename.replace(".mp3", ".wav"))
    
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-i", mp3_path, "-ac", "1", "-ar", "16000", wav_path],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True
        )
    except Exception as e:
        print(f"Error converting {filename}: {e}")
        continue

    print(f"\n[{i+1}/{len(audio_files)}] Transcribing {filename}...")
    
    with sr.AudioFile(wav_path) as source:
        audio = r.record(source)
    
    txt_en = "N/A"
    txt_hi = "N/A"
    
    try:
        txt_en = r.recognize_google(audio, language="en-IN")
    except Exception:
        pass
        
    try:
        txt_hi = r.recognize_google(audio, language="hi-IN")
    except Exception:
        pass

    print(f"  Google en-IN: \"{txt_en}\"")
    print(f"  Google hi-IN: \"{txt_hi}\"")
    
    results[filename] = {
        "en_IN": txt_en,
        "hi_IN": txt_hi
    }
    
    try:
        os.remove(wav_path)
    except Exception:
        pass
try:
    os.rmdir("tmp")
except Exception:
    pass

import json
output_path = "data/google_transcriptions.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
    
print(f"\nSaved all keyless Google transcriptions to {output_path}")
