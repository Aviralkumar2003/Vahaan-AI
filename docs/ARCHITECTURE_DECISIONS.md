# ASR Benchmarking Architecture Decisions


## 1. Metric Justification: LNA vs. WER

### The Industry Standard: Word Error Rate (WER)
Traditionally, ASR pipelines are evaluated using WER, which measures insertions, deletions, and substitutions on a word-by-word basis:
$$\text{WER} = \frac{\text{Insertions} + \text{Deletions} + \text{Substitutions}}{\text{Total Words in Ground Truth}}$$

### Why WER Fails for Hinglish: The "Script Mismatch Fallacy"
For a multilingual hiring platform operating in India, WER is a highly misleading and business-critical metric due to script mismatch:
1. **Script Discrepancy:** If a candidate states their locality as *"Bellandur"* and a highly accurate Hindi ASR transcribes it as `"बेल्लांदुर"` or `"बेलान्दुर"`, the transcription is phonetically and semantically **100% correct**.
   However, because the ground truth is written in Roman characters (*"Bellandur"*), character-by-character WER calculation treats this as a **100% error rate**.
2. **Business Impact Discrepancy:** If an English-only ASR model transcribes *"Chikkabanavara"* as *"cotton kurti"*, the WER might look acceptable because it matches a few short words, but **our backend matching system completely breaks** because the candidate is matched to a job in the wrong part of the city.

### Solution: Locality Name Accuracy (LNA)
We introduced **LNA**, a binary metric ($1$ or $0$) that checks: *Was the core target locality successfully identified in the transcript?*
- LNA accepts the canonical spelling (*"Bellandur"*).
- LNA accepts common Roman phonetic variations (*"belandur"*).
- LNA accepts Devnagari script representations (*"बेल्लांदुर"*).
- **Business Value:** LNA directly maps to job matching success. A high LNA translates directly to more successful candidate placements and higher platform revenue.

---

## 2. Technical Decisions & Recommendations

### Recommendation 1: Hybrid Cloud-Routing Architecture
Instead of relying on a single ASR model, used an intelligent **Hybrid Router**. 

```mermaid
flowchart TD
    A["Voice Input"] --> B["Acoustic Quality / Speech Rate Classifier"]
    B -->|Normal Speed| C["Deepgram Nova-2 Hindi"]
    B -->|Noise / Rushed / Whisper| D["Google Cloud STT (v2 Chirp)"]
    
    C --> E["Post-Processing Entity Normalizer"]
    D --> E
    
    E --> F["Fuzzy Matching Matcher (Soundex/Levenshtein)"]
    F --> G["Canonical Locality Mapping"]
```

#### Why?
* **Cost vs. Accuracy:** Deepgram Nova-2 works well in Quiet Rooms. However, it degrades on rushed speech and whispered audio. 
* Google STT v2 (Chirp) achieved a **perfect 100%** under all extreme noise, whispering, and rushing conditions.
* By routing high-quality audio to Deepgram and noisy/rushed audio to Google, we optimize operational costs while maintaining maximum accuracy.

### Recommendation 2: Reject Self-Hosted CPU Whisper Deployment
It is tempting to suggest self-hosting Whisper models locally to achieve a $0.00 usage-based API cost. **Strongly reject this approach for CPU infrastructure.**
* **The Latency Bottleneck:** Running `whisper-small` locally on a CPU resulted in an average latency of **23.9 seconds per file** (a 5-second recording!).
* **The True Cost of Self-Hosting:** To achieve acceptable real-time latency (<1 second), Whisper models must be hosted on high-performance GPUs . This introduces high, fixed monthly server fees, load balancing complexity, and engineering maintenance overhead that far exceed Cloud API costs at our current scale.

### Recommendation 3: Mandatory Explicit Language Settings
**MUST** explicitly configure Cloud APIs with the Hindi language code (`language=hi` / `hi-IN`). 
* **The Failure Mode:** When left on "auto-detect", both Deepgram and OpenAI APIs default to English acoustic weights for short Hinglish snippets. This resulted in **near-100% blank transcriptions or complete hallucinations**. Specifying `language=hi` instantly unlocked a 42.1% LNA improvement for Deepgram.

---

## 3. Comprehensive Trade-off Analysis

The table below breaks down the key trade-offs evaluated:

| Dimension | Option A: Self-Hosted CPU (Local Whisper) | Option B: Standard Cloud API (Deepgram Nova-2) | Option C: Premium Cloud API (Google STT v2) | Option D: Proposed Hybrid Router (Deepgram + Google) |
| :--- | :--- | :--- | :--- | :--- |
| **Accuracy (LNA)** | Low (31.6% for Small, 0% for Tiny) | Moderate (42.1%) | **Extreme (100.0%)** | **High-Extreme (~80% - 95%)** |
| **Response Latency** | Catastrophic (~13s to 24s) | Moderate (~2.4s) | **Exceptional (~450ms)** | **Optimized (~1.2s average)** |
| **Usage Cost** | **$0.00** | **Low** | High | Optimized|
| **Fixed Infra Cost** | High (Requires dedicated servers) | **None** | **None** | **Minimal** (Requires a lightweight routing script) |
| **Operational Effort**| High (Scaling, hosting, GPU config) | **Extremely Low** | **Extremely Low** | Low (Simple routing rules) |
| **Best Used For** | Background batch processing | Clear, standard user audio | High-noise, rushed, or critical IVR | **Production telecommunication core** |

---

## 4. Future Optimization Roadmap

**Fuzzy String Matching & Double Metaphone:**
   Implement phonetic similarity algorithms (like Double Metaphone or Soundex adjusted for Indian names) combined with Levenshtein distance in our post-processing normalizer. This will map close phonetic errors (e.g., mishearing "Bellandur" as "belandur" or "व़लानजुर") to the correct canonical locality before hitting our job matching database.
