"""Decides whether a visitor may make a call, and records it if so."""

import psycopg

import config

COUNT_CALLS = """
SELECT count(*),
       count(*) FILTER (WHERE created_at > now() - interval '1 hour'),
       count(*) FILTER (WHERE visitor_id = %s),
       count(*) FILTER (WHERE network_id = %s)
FROM voice_calls
"""


class LimitReached(Exception):
    """The message is shown to the visitor."""


def use_one_call(visitor_id: str, network_id: str) -> int:
    """Record one call and return how many this person has left."""
    with psycopg.connect(config.DATABASE_URL, connect_timeout=10) as conn:
        # One visitor at a time: otherwise two clicks at the same moment could both see
        # "one call left" and both get it. The lock is released when this block ends.
        conn.execute("SELECT pg_advisory_xact_lock(hashtext('voice_calls'))")
        total, last_hour, by_person, by_network = conn.execute(
            COUNT_CALLS, (visitor_id, network_id)
        ).fetchone()

        if by_person >= config.CALLS_PER_PERSON:
            raise LimitReached("You've used all your demo calls. Thanks for trying Priya!")
        if by_network >= config.CALLS_PER_NETWORK:
            raise LimitReached("Your network has used all its demo calls.")
        if total >= config.CALLS_IN_TOTAL:
            raise LimitReached("This demo has used all its calls.")
        if last_hour >= config.CALLS_PER_HOUR:
            raise LimitReached("Priya is busy right now. Please try again in an hour.")

        conn.execute(
            "INSERT INTO voice_calls (visitor_id, network_id) VALUES (%s, %s)",
            (visitor_id, network_id),
        )
    return config.CALLS_PER_PERSON - by_person - 1
