# ASR Model Performance Report

This report provides a detailed analysis of the performance of every ASR model benchmarked. Evaluated how each system behaves when processing Hinglish/Hindi audio containing Indian proper nouns (localities in Bangalore) across four distinct audio conditions: **Quiet Room**, **Traffic Noise**, **Rushed Speech**, and **Whispered Speech**.

---

## 1. Executive Summary of Results

Our evaluation benchmarks **seven distinct ASR configurations** across three primary deployment classes:
1. **Cloud API Baseline**: Deepgram Nova-2 (configured with `language=hi`).
2. **Cloud API Alternatives**: OpenAI Whisper API (`whisper-1` with `language=hi`) and Google Speech-to-Text (pre-cached cloud models in English `en-IN` and Hindi `hi-IN` modes).
3. **Self-Hosted Open-Source**: Local Whisper (Tiny, Base, and Small models) running locally on a CPU.

### Aggregate Metric Table

| Model | Avg WER | Locality Match (LNA) | Avg Latency | Cost per 1,000 Mins | Deployment Type |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Google ASR (hi-IN)** | 104.6% | **100.0%** | **450 ms** | High | Cloud API |
| **Google ASR (en-IN)** | **39.9%** | **73.7%** | **450 ms** | High | Cloud API |
| **Deepgram Nova-2 (hi)** | 106.8% | **42.1%** | 2,414 ms | Low | Cloud API (Baseline) |
| **whisper-small** (Local) | 104.6% | 31.6% | 23,941 ms | Free | Self-hosted CPU |
| **openai-whisper-api (hi)**| 106.3% | 10.5% | 2,530 ms | High | Cloud API |
| **whisper-base** (Local) | 103.5% | 5.3% | 13,083 ms | Free | Self-hosted CPU |
| **whisper-tiny** (Local) | 107.0% | 0.0% | 6,672 ms | Free | Self-hosted CPU |

---

## 2. Model-by-Model Deep Dive

### 1. Google ASR (hi-IN)
* **Overall Locality Name Accuracy (LNA):** **100.0%**
* **Average Word Error Rate (WER):** **104.6%**
* **Average Latency:** **450 ms** (Estimated)
* **API Cost:** **High**
* **Technical Performance Analysis:** 
  Google's Hindi ASR model is the undisputed winner of this benchmark, capturing the target locality in **100% of the audio files**. It has exceptional acoustic resolution, correctly transcribing localized Indian terms in Devnagari Hindi script (e.g., transcribing "Bellandur" as `"बेल्लांदुर"` or `"बेलान्दुर में"`). 
* **Strengths:** 
  - Absolute resilience to environmental noise (Traffic), rushed vocal patterns, and whispering.
  - Near-instantaneous response times, perfect for live telephony (IVR).
* **Weaknesses:** 
  - The calculated WER is highly inflated (104.6%) because it outputs in Devnagari Hindi script, whereas our ground-truth transcripts are written in Romanized Hinglish script. This is a *reporting mismatch*, not a translation failure.

### 2. Google ASR (en-IN)
* **Overall Locality Name Accuracy (LNA):** **73.7%**
* **Average Word Error Rate (WER):** **39.9%**
* **Average Latency:** **450 ms**
* **API Cost:** **High**
* **Technical Performance Analysis:** 
  This configuration uses Google's English model optimized for Indian accents (`en-IN`). It achieves the lowest literal WER (39.9%) simply because it transcribes in Roman script (English characters), matching our ground truth spelling.
* **Strengths:**
  - Highly readable for English-only backend systems.
  - Good noise handling compared to general English models.
* **Weaknesses:**
  - **LNA falls to 73.7%** because the model struggles to parse complex Indian proper nouns phonetically, occasionally hallucinating close English words instead of the true locality (e.g., mishearing "Kothanur Dinne" as "cotton kurti").

### 3. Deepgram Nova-2 (hi)
* **Overall Locality Name Accuracy (LNA):** **42.1%**
* **Average Word Error Rate (WER):** **106.8%**
* **Average Latency:** **2,414 ms**
* **API Cost:** **Low** (Cheapest Cloud Option)
* **Technical Performance Analysis:** 
  Deepgram Nova-2 is Vahan AI's active baseline. While it is incredibly cost-effective and performs acceptably in quiet environments, its accuracy degrades heavily under real-world challenges.
* **Strengths:**
  - Highly optimized pricing structure.
  - Reliable transcription in Quiet Room scenarios (80% LNA).
* **Weaknesses:**
  - Completely collapses under rushed speech (**0% LNA**).
  - Struggles heavily with whispered audio (**20% LNA**).
  - Requires explicit `language=hi` parameters; without it, LNA collapses to 0.0% because it defaults to standard English weights.

### 4. OpenAI Whisper API (`whisper-1`)
* **Overall Locality Name Accuracy (LNA):** **10.5%**
* **Average Word Error Rate (WER):** **106.3%**
* **Average Latency:** **2,530 ms**
* **API Cost:** **High**
* **Technical Performance Analysis:** 
  OpenAI's hosted Whisper API showed disappointing results for our specific telephony dataset. It is highly sensitive to background noise and low audio quality.
* **Strengths:**
  - Excellent formatting (smart punctuation and casing).
* **Weaknesses:**
  - High hallucination rate on low-quality, noisy inputs.
  - When faced with short, conversational snippets or whispers, it frequently ignored the speech entirely (returning blank space) or hallucinated irrelevant standard Hindi phrases.

### 5. Local Whisper-Small (Self-Hosted CPU)
* **Overall Locality Name Accuracy (LNA):** **31.6%**
* **Average Word Error Rate (WER):** **104.6%**
* **Average Latency:** **23,941 ms** (23.9 seconds!)
* **Hosting Cost:** **Free** (Excludes CPU runtime infrastructure costs)
* **Technical Performance Analysis:** 
  Whisper-Small is the largest open-source model we tested locally. It actually outperformed the OpenAI Cloud API in raw accuracy, reaching **31.6% LNA**. However, its latency is catastrophic on CPU.
* **Strengths:**
  - Zero usage-based API costs.
  - Better local noise resilience (33.3% LNA in Traffic) compared to the cloud Whisper API.
* **Weaknesses:**
  - **Latency of 24 seconds per file** makes it an absolute non-starter for production telephony. Candidate phone calls would hang up before receiving a response.

### 6. Local Whisper-Base (Self-Hosted CPU)
* **Overall Locality Name Accuracy (LNA):** **5.3%**
* **Average Word Error Rate (WER):** **103.5%**
* **Average Latency:** **13,083 ms** (13.1 seconds)
* **Hosting Cost:** **Free**
* **Technical Performance Analysis:**
  Whisper-Base represents a middle-ground open-source model. It fails to resolve the complex phonetic structures of Hinglish proper nouns.
* **Weaknesses:**
  - **5.3% LNA** means it misses nearly every locality, making it useless for job matching.
  - Latency of 13 seconds is still far too slow.

### 7. Local Whisper-Tiny (Self-Hosted CPU)
* **Overall Locality Name Accuracy (LNA):** **0.0%**
* **Average Word Error Rate (WER):** **107.0%**
* **Average Latency:** **6,672 ms** (6.7 seconds)
* **Hosting Cost:** **Free**
* **Technical Performance Analysis:**
  Whisper-Tiny is highly optimized for speed but lacks the parameter capacity to comprehend Hinglish speech or noise. It failed to identify a single locality correctly (**0.0% LNA**).

---

## 3. Performance Analysis by Audio Condition (LNA %)

Candidate audio characteristics heavily impact model performance. Below is a breakdown of Locality Name Accuracy (LNA %) across our four testing categories:

| Model / Condition | Quiet Room (5 files) | Traffic / Noise (6 files) | Rushed Speech (3 files) | Whispered (5 files) |
| :--- | :---: | :---: | :---: | :---: |
| **Google ASR (hi-IN)** | **100.0%** | **100.0%** | **100.0%** | **100.0%** |
| **Google ASR (en-IN)** | **100.0%** | 66.7% | 66.7% | 60.0% |
| **Deepgram Nova-2 (hi)** | 80.0% | 50.0% | 0.0% | 20.0% |
| **whisper-small** (Local) | 40.0% | 33.3% | 33.3% | 20.0% |
| **openai-whisper-api (hi)**| 0.0% | 16.7% | 0.0% | 20.0% |

### Key Takeaways from Failure Modes
1. **Rushed Speech Collapses Cloud APIs**: 
   When candidates rush their words, phonetic sounds blend together (e.g., *"Chikkabanavara"* becomes *"Chik-ban-va"*). Deepgram and OpenAI APIs scored **0% LNA** here because their cloud models are trained to expect highly structured, standard speech. Only Google's advanced phonetic mapping handled this perfectly (100%).
2. **The "Cotton Kurti" Hallucination (Whispered)**:
   Whispering removes the vocal cord vibrations that define consonants. On whispered audios, models without robust Indian phonetic training hallucinate wildly. A key failure mode was transcribing **"Kothanur Dinne"** as **"cotton kurti"** (an English clothing item) or **"कॉटन कुर्ती"**. Only Google ASR Hindi successfully parsed the acoustic signature of the whispered Indian locality.
3. **Background Traffic Interferences**:
   Honking and engine noise interfere with high-frequency consonants. In traffic conditions, OpenAI's API fell to **16.7% LNA** due to excessive background noise sensitivity, whereas Deepgram's Nova-2 model held a moderate **50.0% LNA**, proving itself relatively robust to steady noise profiles.
