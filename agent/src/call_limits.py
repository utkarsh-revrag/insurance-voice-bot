"""Ends calls at their time limit and refuses calls whose pass has expired.

The talk page's backend (web/) puts the limits in the signed token, so callers can't change
them. Calls from the LiveKit console carry none and have no time limit.
"""

import asyncio
import json
import logging
import time
from dataclasses import dataclass

from livekit.agents import AgentSession, JobContext

logger = logging.getLogger("agent")

GOODBYE_SECONDS = 8  # part of the time limit, kept back for Priya's goodbye
GOODBYE = "That's all the time we have for this demo. Thank you for calling, goodbye!"


@dataclass
class CallLimits:
    max_seconds: "int | None" = None
    start_by: "float | None" = None

    def has_expired(self) -> bool:
        return self.start_by is not None and time.time() > self.start_by


def read_limits(ctx: JobContext) -> CallLimits:
    data = json.loads(ctx.job.metadata or "{}")
    return CallLimits(data.get("max_seconds"), data.get("start_by"))


async def refuse_call(ctx: JobContext) -> None:
    logger.warning("this call's pass has expired, not answering")
    # LiveKit reports a brand-new room as "not found" for about a second, so wait first.
    # Priya hasn't joined it, so ctx.room doesn't know its name yet.
    await asyncio.sleep(3)
    await ctx.delete_room(ctx.job.room.name)
    ctx.shutdown("pass expired")


def start_call_timer(
    ctx: JobContext, session: AgentSession, limits: CallLimits
) -> None:
    if limits.max_seconds is None:
        return
    timer = asyncio.create_task(_end_call_after(ctx, session, limits.max_seconds))
    session.on("close", lambda _: timer.cancel())


async def _end_call_after(
    ctx: JobContext, session: AgentSession, max_seconds: int
) -> None:
    """Say goodbye just before the time limit, then end the call for everyone."""
    await asyncio.sleep(max(max_seconds - GOODBYE_SECONDS, 0))
    try:
        await session.interrupt(force=True)
        goodbye = session.say(GOODBYE, allow_interruptions=False)
        await asyncio.wait_for(goodbye.wait_for_playout(), GOODBYE_SECONDS)
    except Exception:
        logger.warning("goodbye was cut short", exc_info=True)
    finally:
        logger.info("time limit reached, ending the call")
        await ctx.delete_room()
