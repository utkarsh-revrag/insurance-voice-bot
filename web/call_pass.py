"""Makes the signed LiveKit token that lets a visitor into one call with Priya."""

import json
import time
from datetime import timedelta
from uuid import uuid4

from livekit.api import AccessToken, RoomAgentDispatch, RoomConfiguration, VideoGrants

import config

START_WITHIN_SECONDS = 60


def make_call_pass(mode: str) -> str:
    # The agent reads these. They are inside the signed token, so nobody can change them.
    details = {
        "mode": mode,
        "max_seconds": config.MAX_CALL_SECONDS,
        "start_by": int(time.time()) + START_WITHIN_SECONDS,
    }
    return (
        AccessToken(config.LIVEKIT_API_KEY, config.LIVEKIT_API_SECRET)
        .with_identity(f"visitor-{uuid4().hex}")
        .with_ttl(timedelta(seconds=START_WITHIN_SECONDS))
        .with_grants(
            VideoGrants(
                room_join=True,
                room=f"demo-{uuid4().hex}",
                can_publish_sources=["microphone"],
                can_publish_data=False,
            )
        )
        .with_room_config(
            RoomConfiguration(
                agents=[RoomAgentDispatch(agent_name="agent", metadata=json.dumps(details))]
            )
        )
        .to_jwt()
    )
