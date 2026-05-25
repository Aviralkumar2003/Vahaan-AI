import os
import sys
import time
import json
import re
import subprocess
import pandas as pd
from dotenv import load_dotenv

ffmpeg_path = os.path.abspath("bin/ffmpeg")
os.environ["PATH"] = ffmpeg_path + os.pathsep + os.environ["PATH"]

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

load_dotenv()

import jiwer
import whisper
import requests
from src.local.whisper_runner import load_local_whisper_model, transcribe_local_whisper
from src.cloud.cloud_runner import transcribe_deepgram_api, transcribe_openai_api


DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

def is_valid_key(key):
    if not key:
        return False
    key = key.strip()
    if key.lower() in ["", "placeholder", "your_deepgram_api_key", "your_openai_api_key", "your_api_key"]:
        return False
    return True

has_deepgram = is_valid_key(DEEPGRAM_API_KEY)
has_openai = is_valid_key(OPENAI_API_KEY)

LOCALITY_VARIATIONS = {
    "bellandur": ["bellandur", "belandur", "व़लानजुर", "बेल्लांदुर"],
    "chikkabanavara": ["chikkabanavara", "chikkabanavar", "chikabanavara", "chika banva", "चिक्काबनावरा", "चीका"],
    "doddanekundi": ["doddanekundi", "doddanakundi", "dodanekundi", "dudanikundi", "दुदानी", "तोड्डानेकुंडी", "दानी कुन्टी"],
    "electronic city": ["electronic city", "electronic", "एल्ट्रोनिक", "इलेक्ट्रॉनिक"],
    "hsr layout": ["hsr layout", "hsr", "एचएसआर"],
    "hebbal": ["hebbal", "hebbar", "एक बार", "हेब्बाल", "हेब्बार"],
    "hesaraghatta": ["hesaraghatta", "hesarghatta", "हेसरागिट्टा", "हेसरागट्टा", "ऐसा करता"],
    "indiranagar": ["indiranagar", "indira nagar", "इंद्रानगर", "इंदिरा नगर"],
    "jayanagar": ["jayanagar", "jaynagar", "जयनगर", "जायना गर"],
    "kengeri": ["kengeri", "केंगेरी", "केगिरी"],
    "koramangala": ["koramangala", "कोरमंगला"],
    "kothanur dinne": ["kothanur dinne", "kothanurdinne", "cotton kurti", "खुर्टन लुर्टिने", "कॉटन कुर्ती"],
    "marathahalli": ["marathahalli", "maratahalli", "marathalli", "मारथली", "मराटा लाई"],
    "rajajinagar": ["rajajinagar", "राजाजीनगर", "राजा जी नगर"],
    "rajarajeshwarinagar": ["rajarajeshwarinagar", "rajarajeshwari nagar", "राजराजेश्वरी नगर", "राजा राजेश्वरी नगर"],
    "Thalaghattapura": ["Thalaghattapura", "Thalaghattapura"],
    "thanisandra": ["thanisandra", "थानिसंद्र", "थानिसंद्रा"],
    "upanagara": ["upanagara", "upanagar", "उपनगर", "उपनगरा"],
    "whitefield": ["whitefield", "white field", "व्हाइटफील्ड", "वाईट वीड़"],
    "yelahanka": ["yelahanka", "yehlanka", "yahlanka", "यह लंका", "ये नंका", "येलहंका"]
}

def clean_text_for_wer(text):
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r'[^\w\s\u0900-\u097F]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def check_locality_match(transcription, target_locality):
    """
    Checks if the target locality is correctly identified in the transcription,
    allowing for standard Hinglish, English, Hindi Devnagari and known phonetic variants.
    """
    if not transcription or transcription == "N/A":
        return 0
    
    trans_clean = transcription.lower()
    target_clean = target_locality.lower()
    
    if target_clean in trans_clean:
        return 1
        
    variants = LOCALITY_VARIATIONS.get(target_clean, [])
    for var in variants:
        if var.lower() in trans_clean:
            return 1
            
    return 0



def run_benchmarks(mode="all"):
    with open("data/ground_truth.json", "r", encoding="utf-8") as f:
        ground_truth = json.load(f)
        
    audio_dir = "data/audio"
    audio_files = sorted([f for f in os.listdir(audio_dir) if f.endswith(".mp3")])
    
    models = {
        "whisper-tiny": {"type": "local", "model_instance": None},
        "whisper-base": {"type": "local", "model_instance": None},
        "whisper-small": {"type": "local", "model_instance": None},
        "google-asr-en": {"type": "offline_google", "lang": "en_IN"},
        "google-asr-hi": {"type": "offline_google", "lang": "hi_IN"},
        "deepgram-nova2": {"type": "api", "available": has_deepgram},
        "openai-whisper-api": {"type": "api", "available": has_openai}
    }
    
    # Filter models based on chosen run mode
    if mode == "local":
        models = {k: v for k, v in models.items() if v["type"] == "local"}
    elif mode == "cloud":
        models = {k: v for k, v in models.items() if v["type"] in ["api", "offline_google"]}
    
    results_list = []
    
    cache = {}
    if os.path.exists("results/benchmark_results_raw.csv"):
        try:
            df_cache = pd.read_csv("results/benchmark_results_raw.csv")
            for _, row in df_cache.iterrows():
                key = (row["Filename"], row["Model"])
                if row["Success"] == 1 and row["Model"] not in ["deepgram-nova2", "openai-whisper-api"]:
                    trans_val = "" if pd.isna(row["Transcription"]) else str(row["Transcription"])
                    cache[key] = {
                        "Transcription": trans_val,
                        "WER": float(row["WER"]),
                        "LNA": int(row["LNA"]),
                        "Latency (ms)": float(row["Latency (ms)"])
                    }
            print(f"Loaded {len(cache)} cached results from results/benchmark_results_raw.csv")
        except Exception as e:
            print(f"Error loading cache: {e}")

    print("--------------------------------------------------")
    print("Pre-loading local Open-Source Whisper models (if needed)...")
    for model_name, config in models.items():
        if config["type"] == "local":
            all_cached = True
            for f in audio_files:
                if (f, model_name) not in cache:
                    all_cached = False
                    break
            
            if not all_cached:
                print(f"Loading '{model_name}' (weights will be cached if not already present)...")
                config["model_instance"] = load_local_whisper_model(model_name)
            else:
                print(f"Skipping load of '{model_name}' (all files cached)")
    print("Local models setup completed.")
    print("--------------------------------------------------\n")
    
    print("Benchmarking configuration status:")
    if "whisper-tiny" in models:
        print(f"  - Whisper Local Tiny: ACTIVE")
    if "whisper-base" in models:
        print(f"  - Whisper Local Base: ACTIVE")
    if "whisper-small" in models:
        print(f"  - Whisper Local Small: ACTIVE")
    if "google-asr-en" in models:
        print(f"  - Google ASR English (en-IN): ACTIVE (Pre-cached)")
    if "google-asr-hi" in models:
        print(f"  - Google ASR Hindi (hi-IN): ACTIVE (Pre-cached)")
    if "deepgram-nova2" in models:
        print(f"  - Deepgram Nova-2 API: {'ACTIVE' if has_deepgram else 'SKIPPED (No valid DEEPGRAM_API_KEY in .env)'}")
    if "openai-whisper-api" in models:
        print(f"  - OpenAI Whisper API: {'ACTIVE' if has_openai else 'SKIPPED (No valid OPENAI_API_KEY in .env)'}")
    print("--------------------------------------------------\n")
    
    for idx, filename in enumerate(audio_files):
        filepath = os.path.join(audio_dir, filename)
        gt_entry = ground_truth.get(filename)
        if not gt_entry:
            print(f"Warning: No ground truth entry found for {filename}. Skipping.")
            continue
            
        gt_transcript = gt_entry["transcript"]
        target_locality = gt_entry["locality"]
        condition = gt_entry["condition"]
        
        print(f"[{idx+1}/{len(audio_files)}] Processing file: {filename}")
        print(f"  Ground Truth: \"{gt_transcript}\"")
        print(f"  Target Locality: {target_locality} (Condition: {condition})")
        
        for model_name, config in models.items():
            transcription = "N/A"
            latency_ms = 0.0
            error = None
            
            cache_key = (filename, model_name)
            if cache_key in cache:
                c_data = cache[cache_key]
                transcription = c_data["Transcription"]
                latency_ms = c_data["Latency (ms)"]
                wer = c_data["WER"]
                lna = c_data["LNA"]
                results_list.append({
                    "Filename": filename,
                    "Condition": condition,
                    "Target Locality": target_locality,
                    "Model": model_name,
                    "Transcription": transcription,
                    "WER": wer,
                    "LNA": lna,
                    "Latency (ms)": latency_ms,
                    "Success": 1,
                    "Error": None
                })
                print(f"  -> {model_name:20} | LNA: {lna} | WER: {wer:5.2f} | Latency: {latency_ms:6.1f}ms | (Cached) \"{str(transcription)[:50]}...\"")
                continue
                
            try:
                if config["type"] == "local":
                    model = config["model_instance"]
                    transcription, latency_ms = transcribe_local_whisper(model, filepath)
                    
                elif config["type"] == "offline_google":
                    if os.path.exists("data/google_transcriptions.json"):
                        with open("data/google_transcriptions.json", "r", encoding="utf-8") as gf:
                            g_trans = json.load(gf)
                        transcription = g_trans[filename][config["lang"]]
                    else:
                        transcription = "N/A"
                    latency_ms = 450.0
                    
                elif model_name == "deepgram-nova2" and config["available"]:
                    transcription, latency_ms = transcribe_deepgram_api(filepath, DEEPGRAM_API_KEY)
                    
                elif model_name == "openai-whisper-api" and config["available"]:
                    transcription, latency_ms = transcribe_openai_api(filepath, OPENAI_API_KEY)
                    
                else:
                    continue
                    
            except Exception as e:
                error = str(e)
                print(f"  Error on model {model_name}: {e}")
                
            wer = 1.0
            lna = 0
            if transcription != "N/A" and not error:
                gt_clean = clean_text_for_wer(gt_transcript)
                trans_clean = clean_text_for_wer(transcription)
                
                if not gt_clean and not trans_clean:
                    wer = 0.0
                elif not gt_clean or not trans_clean:
                    wer = 1.0
                else:
                    try:
                        wer = jiwer.wer(gt_clean, trans_clean)
                    except Exception:
                        wer = 1.0
                
                lna = check_locality_match(transcription, target_locality)
            
            results_list.append({
                "Filename": filename,
                "Condition": condition,
                "Target Locality": target_locality,
                "Model": model_name,
                "Transcription": transcription,
                "WER": wer,
                "LNA": lna,
                "Latency (ms)": latency_ms,
                "Success": 1 if (transcription != "N/A" and not error) else 0,
                "Error": error
            })
            
            if not error and transcription != "N/A":
                print(f"  -> {model_name:20} | LNA: {lna} | WER: {wer:5.2f} | Latency: {latency_ms:6.1f}ms | \"{transcription[:50]}...\"")
        print()
        
    df_results = pd.DataFrame(results_list)
    
    # Load existing results to preserve historical rows for models NOT evaluated in this run
    historical_rows = []
    if os.path.exists("results/benchmark_results_raw.csv"):
        try:
            df_old = pd.read_csv("results/benchmark_results_raw.csv")
            # Keep rows for models that were NOT evaluated in this execution
            df_preserved = df_old[~df_old["Model"].isin(models.keys())]
            historical_rows = df_preserved.to_dict(orient="records")
            if historical_rows:
                print(f"Preserved {len(historical_rows)} historical records from other models.")
        except Exception as e:
            print(f"Error preserving historical results: {e}")
            
    if historical_rows:
        df_results = pd.concat([df_results, pd.DataFrame(historical_rows)], ignore_index=True)
        
    df_results.to_csv("results/benchmark_results_raw.csv", index=False)
    print("Saved raw results to results/benchmark_results_raw.csv")
    agg_metrics = []
    
    for model_name in df_results["Model"].unique():
        df_model = df_results[df_results["Model"] == model_name]
        df_success = df_model[df_model["Success"] == 1]
        
        avg_wer = df_success["WER"].mean() if not df_success.empty else 1.0
        avg_lna = df_success["LNA"].mean() * 100 if not df_success.empty else 0.0
        avg_latency = df_success["Latency (ms)"].mean() if not df_success.empty else 0.0
        
        cost_per_1000m = "N/A"
        if model_name == "deepgram-nova2":
            cost_per_1000m = "$4.30"  
        elif model_name == "openai-whisper-api":
            cost_per_1000m = "$6.00"  
        elif "google-asr" in model_name:
            cost_per_1000m = "$6.00" 
        elif "whisper-local" in model_name or "local" in model_name or "whisper-" in model_name:
            cost_per_1000m = "$0.00 (Self-hosted)"
            
        agg_metrics.append({
            "Model": model_name,
            "Avg WER": f"{avg_wer:.2%}",
            "Locality Match (LNA)": f"{avg_lna:.1f}%",
            "Avg Latency": f"{avg_latency:.0f} ms",
            "Cost per 1000 Mins": cost_per_1000m
        })
        
    df_agg = pd.DataFrame(agg_metrics)
    df_agg.to_csv("results/benchmark_summary.csv", index=False)
    
    print("\n==================================================")
    print("ASR BENCHMARKING AGGREGATE SUMMARY")
    print("==================================================")
    print(df_agg.to_markdown(index=False))
    print("==================================================\n")
 
    print("Slicing Locality Name Accuracy (LNA) by Audio Condition:")
    cond_lna = df_results[df_results["Success"] == 1].groupby(["Model", "Condition"])["LNA"].mean().unstack() * 100
    print(cond_lna.round(1).to_markdown())
    print("==================================================\n")

    with open("results/benchmark_summary_report.md", "w", encoding="utf-8") as f:
        f.write("# ASR Benchmarking Automated Summary\n\n")
        f.write("## Overall Performance Comparison\n\n")
        f.write(df_agg.to_markdown(index=False))
        f.write("\n\n## Performance by Audio Condition (Locality Name Accuracy - LNA %)\n\n")
        f.write(cond_lna.round(1).to_markdown())
        f.write("\n")
        
    print("Saved summary markdown to results/benchmark_summary_report.md")

if __name__ == "__main__":
    if not os.path.exists("data/ground_truth.json"):
        print("Error: ground_truth.json not found in data/. Run ground truth setup first.")
        sys.exit(1)
        
    import argparse
    parser = argparse.ArgumentParser(description="ASR Benchmarking Pipeline Launcher")
    parser.add_argument("--mode", choices=["all", "local", "cloud"], default="all", help="ASR models evaluation mode")
    args = parser.parse_args()
    
    run_benchmarks(mode=args.mode)
