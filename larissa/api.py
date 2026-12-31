"""Loopback sandbox for synthetic data. No authentication."""

from pathlib import Path
from threading import Lock

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field, StrictBool

from .session import session
from .vision import Scan
from .voice import CaptionVoice


class Target(BaseModel):
    home: str = Field(pattern=r"^[a-z0-9-]{1,48}$")
    slot: str = Field(pattern=r"^[a-z0-9-]{1,48}$")


class Capture(Target):
    scan: Scan


class Decision(BaseModel):
    approve: StrictBool


class Question(Target):
    question: str = Field(min_length=1, max_length=512)


def create_app(folder=Path(".larissa"), voice=None):
    app = FastAPI(title="Larissa · synthetic walkthrough")
    voice = voice or CaptionVoice()
    lock = Lock()

    @app.post("/scans")
    def scan(body: Capture):
        with lock, session(folder) as run:
            return run.scan(body.home, body.slot, body.scan)

    @app.post("/scans/{ticket}/decision")
    def decide(ticket: str, body: Decision):
        with lock, session(folder) as run:
            try:
                return run.resume(ticket, body.approve)
            except ValueError as exc:
                raise HTTPException(409, "No pending scan") from exc

    @app.post("/ask")
    def ask(body: Question):
        with lock, session(folder) as run:
            return run.ask(body.home, body.slot, body.question)

    @app.post("/captions")
    def captions(body: Question):
        return StreamingResponse(
            voice.stream(ask(body)["answer"]), media_type="text/plain"
        )

    return app


app = create_app()
