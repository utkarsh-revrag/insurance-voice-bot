# Insurance voice bot (P2)

**Priya** is a voice assistant for a fictional insurer, Sunrise Insurance. She talks to a caller,
works out what cover they need (health, term life or motor; who it's for; ages; existing cover;
budget; city; a callback time), summarises it, and promises an advisor callback.
Built for **FDE training, weeks 1–2**, on [LiveKit Agents](https://docs.livekit.io/agents/).

- **Talk to Priya:** https://insurance-voice-bot-kappa.vercel.app (3 calls of 2 minutes each; see [Call limits](#call-limits))
- **Demo video:** [all three talk modes, ending with a full 2-minute call](https://drive.google.com/file/d/16ERVIgZcLyI47_9Jj9wPKkM0-gP7PG-m/view) (needs a RevRag login)
- **Agent code:** [`agent/src/agent.py`](agent/src/agent.py) for the models, [`agent/src/talk_modes.py`](agent/src/talk_modes.py) for the turn settings, [`agent/src/prompt.py`](agent/src/prompt.py) for the prompt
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

Priya's instructions are in [`agent/src/prompt.py`](agent/src/prompt.py):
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
- **Talk page:** https://insurance-voice-bot-kappa.vercel.app, a small page and FastAPI backend in `web/`.
  Vercel redeploys it when `main` changes (Root Directory `web`).
- Don't run `lk agent dev` while testing the deployed agent, or your local copy may answer the call.

## Talk modes

The page has three buttons, so people can feel the setting changes from [`NOTES.md`](NOTES.md):

| Button | Setting | What you notice |
|---|---|---|
| **Normal** | LiveKit's turn detector, interruptions on | She waits while you think, and stops when you interrupt |
| **Impatient** | Silence only (VAD) | She replies as soon as you pause, even mid-sentence |
| **Won't stop talking** | Interruptions off | She finishes her sentence even if you talk over her |

It is one agent, not three. The backend puts the chosen mode in the signed pass, and Priya reads it
when the call starts. The settings are in [`agent/src/talk_modes.py`](agent/src/talk_modes.py).

## Call limits

Priya runs on free LiveKit credits (about 50 minutes of talking), so the talk page limits how much
people can use her.

| Limit | Default | In simple words | Setting |
|---|---|---|---|
| Call length | 2 minutes | Priya says goodbye and ends the call | `MAX_CALL_SECONDS` |
| Per person | 3 calls | Each browser gets 3 calls, enough to try every mode, remembered with a cookie | `CALLS_PER_PERSON` |
| Per network | 15 calls | People on the same Wi-Fi or office network share 15 calls | `CALLS_PER_NETWORK` |
| Per hour | 15 calls | Everyone together can make 15 calls in any hour | `CALLS_PER_HOUR` |
| In total | 15 calls | After 15 calls the demo stops | `CALLS_IN_TOTAL` |

**How it works**

1. A visitor clicks **Talk to Priya**, and the page asks the backend for a call.
2. The backend counts earlier calls in the `voice_calls` table. If a limit is reached, it says no.
3. Otherwise it records the call and gives the browser a signed pass that works for one call.
4. The time limit is inside the pass. Priya reads it and ends the call herself, so changing the web
   page doesn't give anyone more time.

**What it can't do:** there is no login, so "per person" really means "per browser". Someone who
switches browsers or clears their cookies gets 3 more calls. The total limit still applies to them,
and that is what protects the credits.

**To change a limit,** set it in `web/.env`, or in Vercel's environment variables and then redeploy.
The defaults are in `web/config.py`. Set `CALLS_IN_TOTAL` to 0 to switch the demo off. To start
counting again, empty the table with `TRUNCATE voice_calls;`.

### Run the talk page locally

Run `web/schema.sql` once in your Postgres database, copy `web/.env.example` to `web/.env`, fill it
in, then from `web/`:

```bash
uv run uvicorn main:app --reload
```

## Project layout

```
.
├── agent/                 # LiveKit's Python agent starter, customised
│   ├── src/agent.py       # Priya: models and call setup
│   ├── src/prompt.py      # what Priya says and how she behaves
│   ├── src/talk_modes.py  # the settings behind each talk mode
│   ├── src/call_limits.py # ends calls at the time limit
│   ├── livekit.toml       # which LiveKit agent to deploy to (no secrets)
│   ├── pyproject.toml     # dependencies (uv)
│   ├── uv.lock
│   └── .env.example       # LIVEKIT_* names, no values
├── web/                   # talk page and its backend
│   ├── main.py            # checks the limits, then hands out a call pass
│   ├── config.py          # settings, including every limit
│   ├── limits.py          # counts calls in Postgres
│   ├── visitors.py        # recognises returning visitors
│   ├── call_pass.py       # makes the signed LiveKit token
│   └── public/            # the page itself
├── NOTES.md               # the three setting changes
└── README.md
```

Secrets stay in `agent/.env.local`, which is git-ignored and never committed.
