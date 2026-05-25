# ASR Benchmarking Automated Summary

## Overall Performance Comparison

| Model              | Avg WER   | Locality Match (LNA)   | Avg Latency   | Cost per 1000 Mins   |
|:-------------------|:----------|:-----------------------|:--------------|:---------------------|
| google-asr-en      | 39.89%    | 73.7%                  | 450 ms        | $6.00                |
| google-asr-hi      | 104.56%   | 100.0%                 | 450 ms        | $6.00                |
| deepgram-nova2     | 106.78%   | 42.1%                  | 2064 ms       | $4.30                |
| openai-whisper-api | 106.32%   | 10.5%                  | 1786 ms       | $6.00                |
| whisper-tiny       | 109.06%   | 5.3%                   | 4264 ms       | $0.00 (Self-hosted)  |
| whisper-base       | 103.68%   | 5.3%                   | 6306 ms       | $0.00 (Self-hosted)  |
| whisper-small      | 111.00%   | 31.6%                  | 20298 ms      | $0.00 (Self-hosted)  |

## Performance by Audio Condition (Locality Name Accuracy - LNA %)

| Model              |   Quiet Room |   Rushed |   Traffic |   Whispered |
|:-------------------|-------------:|---------:|----------:|------------:|
| deepgram-nova2     |           80 |      0   |      50   |          20 |
| google-asr-en      |          100 |     66.7 |      66.7 |          60 |
| google-asr-hi      |          100 |    100   |     100   |         100 |
| openai-whisper-api |            0 |      0   |      16.7 |          20 |
| whisper-base       |            0 |      0   |      16.7 |           0 |
| whisper-small      |           40 |     33.3 |      33.3 |          20 |
| whisper-tiny       |           20 |      0   |       0   |           0 |
