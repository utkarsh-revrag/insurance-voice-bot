"""The three ways to talk to Priya, one for each setting change in NOTES.md.

The talk page puts the chosen mode in the signed token. Calls from the LiveKit console carry
none and get the normal mode.
"""

import json

from livekit.agents import JobContext, TurnHandlingOptions, inference


def read_mode(ctx: JobContext) -> str:
    return json.loads(ctx.job.metadata or "{}").get("mode", "normal")


def turn_handling_for(mode: str) -> TurnHandlingOptions:
    # Normal: LiveKit's turn detector listens to the words and the tone to decide whether the
    # caller has finished. Interruptions are on by default.
    options = TurnHandlingOptions(
        turn_detection=inference.TurnDetector(),
        # Start preparing the reply while waiting for the caller to finish
        preemptive_generation={"enabled": True},
    )
    if mode == "impatient":
        # Only listens for silence, so a pause mid-sentence counts as finished
        options["turn_detection"] = "vad"
    elif mode == "unstoppable":
        # Keeps talking when the caller speaks over her, and drops what they said
        options["interruption"] = {"enabled": False}
    return options
