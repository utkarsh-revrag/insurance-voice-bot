"""The talk page's backend: checks the limits, then hands out a pass for one call."""

import logging
from pathlib import Path
from typing import Literal

import psycopg
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import config
from call_pass import make_call_pass
from limits import LimitReached, use_one_call
from visitors import get_network_id, get_visitor_id, remember_visitor

logger = logging.getLogger("talk-page")

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


class CallIn(BaseModel):
    # The settings behind each mode are in agent/src/talk_modes.py
    mode: Literal["normal", "impatient", "unstoppable"]


@app.post("/api/call")
def start_call(call: CallIn, request: Request, response: Response):
    visitor_id = get_visitor_id(request)
    try:
        calls_left = use_one_call(visitor_id, get_network_id(request))
    except LimitReached as reason:
        raise HTTPException(429, str(reason)) from reason
    except psycopg.Error as error:
        # If we can't count calls, don't allow any
        logger.exception("could not check the limits")
        raise HTTPException(503, "Something went wrong. Please try again later.") from error

    remember_visitor(response, visitor_id)
    response.headers["Cache-Control"] = "no-store"
    return {
        "url": config.LIVEKIT_URL,
        "token": make_call_pass(call.mode),
        "max_seconds": config.MAX_CALL_SECONDS,
        "calls_left": calls_left,
    }


# Vercel serves public/ itself and leaves it out of the backend, so only do this locally
if not config.IS_LIVE:
    app.mount("/", StaticFiles(directory=Path(__file__).parent / "public", html=True))
