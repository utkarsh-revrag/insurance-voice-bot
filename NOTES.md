# P2 setting-change notes

Three settings changed one at a time on the Priya insurance bot, each tested in LiveKit's Agent
Console. Evidence comes from LiveKit Agent Observability (session traces and logs, read with
`lk analytics session ...`), not just from listening.

The voice is set in [`agent/src/agent.py`](agent/src/agent.py), and turn detection and interruptions in
[`agent/src/talk_modes.py`](agent/src/talk_modes.py). You can try changes 2 and 3 yourself on the
[talk page](https://insurance-voice-bot-kappa.vercel.app).

## 1. Voice (TTS)

| | |
|---|---|
| **What I changed** | TTS voice: the starter's default Fish Audio voice (male) → Fish Audio **Laura** (female), then → **Cartesia Sonic 3 "Jacqueline"** (female) |
| **What I expected** | A female voice that fits "Priya", with the same speed and responsiveness |
| **What happened** | Laura sounded right, but later calls had gaps in the middle of sentences. The agent logs showed `flush audio emitter due to slow audio generation` 15–35 times per call: Fish Audio was generating audio slower than real time. After switching to Cartesia Sonic 3 the voice was smooth, and the warning dropped to 5 in the next call. |
| **Takeaway** | Voice quality is also a latency problem. A slow TTS provider makes the bot sound broken even when everything else is fine. Check the logs before blaming the settings. |

## 2. Turn detection

| | |
|---|---|
| **What I changed** | `turn_detection`: LiveKit's smart turn-detector model (`inference.TurnDetector()`) → silence only (`"vad"`) |
| **What I expected** | Silence-only detection would end my turn on any pause and cut off unfinished sentences; the smart model would wait |
| **What happened** | With `"vad"`, saying *"I'm thinking of me and my..."* and pausing made Priya reply immediately to half a sentence. With the smart detector she waited. The traces (`eou_wait` spans) confirm it: VAD sessions used a **fixed 0.5 s** wait on every turn and never extended it; smart-detector sessions **varied between 0.3 s and 2.5 s**, extending the wait mid-sentence (the caller resumed without being cut off **8 times** in one session) and replying faster when the sentence was clearly finished. |
| **Takeaway** | VAD is a pure silence timer. The smart detector is both more patient mid-sentence and faster at the end of a sentence, so it stays the default. |

## 3. Interruptions

| | |
|---|---|
| **What I changed** | Interruptions: on (default) → off (`interruption={"enabled": False}`) |
| **What I expected** | Priya would keep talking when I spoke over her, and might ignore what I said |
| **What happened** | Priya kept talking to the end of her sentence when I spoke over her. The logs recorded `skipping reply to user input, current speech generation cannot be interrupted` 3 times in one call: what I said during her turn was dropped. With interruptions on (the default), she stops within about half a second and listens. |
| **Takeaway** | Turning interruptions off makes the bot feel like it isn't listening. Callers expect barge-in, so it stays on. |

## Final settings (used for the demo recording)

| Setting | Value |
|---|---|
| STT | `assemblyai/assemblyai-stt-3-7-realtime-agent` (LiveKit Inference) |
| LLM | `google/gemma-4-31b-it` (LiveKit Inference) |
| TTS | `cartesia/sonic-3`, voice Jacqueline (LiveKit Inference), expressive mode on |
| Turn detection | `inference.TurnDetector()` |
| Interruptions | Default (on) |
| Noise cancellation | ai-coustics `QUAIL_VF_S` |
