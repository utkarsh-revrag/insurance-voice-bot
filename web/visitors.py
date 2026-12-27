"""Recognises returning visitors without a login."""

import hashlib
import hmac
from uuid import UUID, uuid4

from fastapi import Request, Response

import config

COOKIE = "priya_visitor"
REMEMBER_SECONDS = 180 * 24 * 60 * 60


def get_visitor_id(request: Request) -> str:
    """The ID from the visitor's cookie, or a new one for a first visit."""
    try:
        return str(UUID(request.cookies.get(COOKIE, "")))
    except ValueError:
        return str(uuid4())


def get_network_id(request: Request) -> str:
    """The visitor's internet address, scrambled so the real one is never stored."""
    # Vercel sets x-real-ip itself. Anywhere else a visitor could fake it, so ignore it.
    address = request.headers.get("x-real-ip") if config.IS_LIVE else None
    address = address or request.client.host
    key = config.LIVEKIT_API_SECRET.encode()
    return hmac.new(key, address.encode(), hashlib.sha256).hexdigest()


def remember_visitor(response: Response, visitor_id: str) -> None:
    response.set_cookie(
        COOKIE,
        visitor_id,
        max_age=REMEMBER_SECONDS,
        httponly=True,
        secure=config.IS_LIVE,
        samesite="lax",
    )
