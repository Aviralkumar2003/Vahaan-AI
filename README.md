# Vahan AI: Automatic Speech Recognition (ASR) Benchmarking Pipeline

This repository contains a clean, production-grade benchmarking pipeline to evaluate Automatic Speech Recognition (ASR) systems. 

The evaluation benchmarks systems against our baseline, **Deepgram Nova-2**, on conversational Hinglish/Hindi speech across **20 audio files** recorded under varying audio conditions (Traffic noise, Whispered, Rushed, and Quiet Room) containing Indian proper nouns (Bangalore localities).

---

## 📁 Logical Directory Structure

The files in the workspace have been organized into the following logical structure:

```
├── bin/
│   └── ffmpeg/               # Local FFmpeg static executables (unzipped via src/download_ffmpeg.py)
├── data/
│   ├── audio/                # Original 20 MP3 locality audio recordings
│   ├── drafts/               # Initial offline transcriptions (Tiny/Base Whisper drafts)
│   ├── google_transcriptions.json # Pre-cached keyless Google ASR transcripts (en-IN and hi-IN)
│   └── ground_truth.json     # Absolute gold-standard Hinglish & Hindi transcripts mapped to canonical localities
├── results/
│   ├── benchmark_results_raw.csv  # Combined CSV containing raw word-by-word transcription details
│   ├── benchmark_summary.csv # Combined aggregate comparison statistics (WER, LNA, Latency, Cost)
│   └── benchmark_summary_report.md # Automated Markdown report showing overall comparisons
├── src/
│   ├── local/                # Sub-directory for all local model scripts
│   │   ├── whisper_runner.py # Local Whisper inference runner module
│   │   ├── transcribe_small.py # Helper script for running Whisper-small model
│   │   └── scratch_transcribe.py # Helper script for running Whisper-base model
│   ├── cloud/                # Sub-directory for all cloud model clients
│   │   ├── cloud_runner.py   # REST client implementation for Deepgram Nova-2 and OpenAI Whisper
│   │   └── google_transcribe.py # Keyless Google Speech ASR pre-caching client
│   ├── benchmark.py          # Main benchmarking orchestrator (with dynamic import router & cache preservation)
│   └── download_ffmpeg.py    # Utility script to install local FFmpeg static binaries programmatically
├── .env                      # API Credentials (loaded from local workspace)
├── requirements.txt          # Python package requirements
├── run.py                    # Global launcher interface
└── README.md                 # This documentation file
```

---

## 🚀 Getting Started

### 1. Prerequisities & Environment Setup
Our environment is already configured in `.venv`. To manually initialize it elsewhere, simply run:
```bash
python -m venv .env
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Add API Credentials
To execute the live managed cloud runs (Deepgram and OpenAI Whisper API), please configure your API keys in the `.env` file located in the root directory:
```env
DEEPGRAM_API_KEY=your_real_deepgram_api_key
OPENAI_API_KEY=your_real_openai_api_key
```
*If these keys are left as placeholders, the script will gracefully skip their live calls and benchmark using the remaining cached and local models.*

### 3. Launching the Interface
We have provided a unified entry-point launcher in the root folder. Simply execute:
```bash
.venv\Scripts\python.exe run.py
```
This launcher allows you to:
1. **Run Benchmarks**: Opens a submenu allowing you to selectively run:
    - **All Models**: Evaluates all local and cloud configurations.
    - **Local Models Only**: Evaluates local Whisper-Tiny/Base/Small models on CPU.
    - **Cloud Models Only**: Evaluates live cloud APIs (Deepgram + OpenAI + cached Google).
2. **Setup Local FFmpeg**: Re-verifies or downloads static FFmpeg binaries locally inside `bin/ffmpeg` so python decoders run anywhere out-of-the-box.
3. **View Summary Report**: Displays the latest comparative report directly inside your terminal window.

---

## Evaluation Metrics Overview

Standard ASR evaluation relies purely on **Word Error Rate (WER)**. However, standard WER is heavily flawed for Indian conversational speech due to the **"Script Mismatch Fallacy"**:
* When a speaker says *"Bellandur mein"* (Hinglish) and the model transcribes it in Devnagari Hindi (*"बेलान्दुर में"*), character-level WER spikes past 100%, despite **100% semantic and phonetic accuracy**.
* Traditional Western ASR models that hallucinate a wrong English word (e.g. transcribing *"Chikkabanavara"* as *"cotton kurti"*) get a deceptively low WER but completely break the platform's job matching logic.

To address this, we introduced **Locality Name Accuracy (LNA)**:
* **Definition**: A binary metric (1 or 0) indicating whether the core target proper noun (the locality where the candidate is matching for a job) was successfully captured in the transcription (allowing for Devnagari, English, and common Hinglish phonetic variations).

---

## Dynamic Evaluation & Database Integrity

Running local Whisper models on a CPU is slow. To make iteration fast, cheap, and modular, we implemented a dual-optimization approach:
* **Automated Caching Layer**: The pipeline scans `results/benchmark_results_raw.csv` to cache successful runs for local Whisper models and pre-cached Google ASR, skipping redundant computation.
* **Selective Execution Options**: The launcher and CLI allow you to run only the models you want:
  ```bash
  python src/benchmark.py --mode local  # Local Whisper only
  python src/benchmark.py --mode cloud  # Cloud APIs + Google only
  python src/benchmark.py --mode all    # Evaluate all models
  ```
* **Cumulative Database Preservation**: When evaluating a subset of models (e.g. `--mode cloud`), the benchmark engine loads previous results, preserves the historical data of the models that were *not* run, and merges them into the final report. This keeps your benchmark report complete and cumulative at all times!
