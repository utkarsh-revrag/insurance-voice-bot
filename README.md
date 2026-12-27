# Insurance voice bot (P2)

**Priya** is a voice assistant for a fictional insurer, Sunrise Insurance. She talks to a caller,
works out what cover they need (health, term life or motor; who it's for; ages; existing cover;
budget; city; a callback time), summarises it, and promises an advisor callback.
Built for **FDE training, weeks 1–2**, on [LiveKit Agents](https://docs.livekit.io/agents/).

- **Agent code:** [`agent/src/agent.py`](agent/src/agent.py), which holds the prompt, models and turn settings
- **Setting-change notes:** [`NOTES.md`](NOTES.md), covering voice, turn detection and interruptions, with evidence
- **LiveKit Cloud project:** `insurance-voice-bot` · `wss://insurance-voice-bot-3z5qqpj0.livekit.cloud`

## How it works

```
Caller (browser mic) → LiveKit Cloud room → agent on LiveKit Cloud (Mumbai)
  STT (AssemblyAI) → LLM (Gemma 4 31B) → TTS (Cartesia Sonic 3) → back to the caller
```

Every model runs through **LiveKit Inference**, so the only credentials are the LiveKit project's
`LIVEKIT_URL`, `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET`. No OpenAI, Deepgram or Cartesia keys.
LiveKit's turn detector decides when the caller has finished, and interruptions (barge-in) are on.

## The prompt

Priya's instructions are in the `Assistant` class in [`agent/src/agent.py`](agent/src/agent.py):
voice output rules (short plain sentences, numbers spelled out), the seven qualifying questions
asked one at a time, and guardrails: no premium quotes or claim promises, never ask for OTPs,
PAN, Aadhaar, policy numbers or bank details, no detailed medical questions, and end politely if
the caller isn't interested.

## Run it

You need [uv](https://docs.astral.sh/uv/) and the [LiveKit CLI](https://docs.livekit.io/intro/basics/cli/)
(`brew install livekit-cli`), and a LiveKit Cloud project linked with `lk cloud auth`.

```bash
cd agent
lk app env -w        # writes LIVEKIT_* into .env.local (git-ignored)
uv sync
lk agent dev         # runs the agent and prints an Agent Console link
```

Open the Agent Console link, click **Start a session**, allow the microphone, and talk to Priya.

## Deployment

- **Agent:** LiveKit Cloud, region `ap-south` (Mumbai). First deployed with `lk agent create`; after a
  code change, run `lk agent deploy` from `agent/`. LiveKit supplies the `LIVEKIT_*` keys.
- Don't run `lk agent dev` while testing the deployed agent, or your local copy may answer the call.

## Project layout

```
.
├── agent/                 # LiveKit's Python agent starter, customised
│   ├── src/agent.py       # Priya: prompt, models, turn settings
│   ├── livekit.toml       # which LiveKit agent to deploy to (no secrets)
│   ├── pyproject.toml     # dependencies (uv)
│   ├── uv.lock
│   └── .env.example       # LIVEKIT_* names, no values
├── NOTES.md               # the three setting changes
└── README.md
```

Secrets stay in `agent/.env.local`, which is git-ignored and never committed.
