"""Offline illustration of appliance identity and model-scoped lookup."""

import re
import sqlite3
from enum import Enum


class Capture(Enum):
    RETAKE = "Ask for a clearer label"
    CONFIRM = "Ask the resident to confirm the model"
    SAVED = "Recorded"
    REPEAT = "Already recorded"
    CONFLICT = "Check whether the appliance was replaced"


# Invented excerpts. The same symptom has different evidence for each model.
GUIDES = {
    ("K-42", "click"): ("K-42 §2", "A click can precede ice release."),
    ("K-43", "click"): ("K-43 §5", "The door latch clicks when it engages."),
}


def prepare(db: sqlite3.Connection) -> None:
    db.execute("""
        CREATE TABLE IF NOT EXISTS appliances (
            home TEXT NOT NULL,
            slot TEXT NOT NULL,
            model TEXT NOT NULL,
            PRIMARY KEY (home, slot)
        )
    """)


def capture(db, home: str, slot: str, label: str, *, confirmed=False) -> Capture:
    """Accept one model line from simulated OCR. Never persist the raw label."""
    if not home.strip() or not slot.strip():
        raise ValueError("Both home and appliance slot are required")
    lines = [line.strip().upper() for line in label.splitlines()
             if re.match(r"^\s*model\b", line, re.I)]
    if len(lines) != 1:
        return Capture.RETAKE
    match = re.fullmatch(r"MODEL\s*:\s*([A-Z]+-\d{2})", lines[0], re.ASCII)
    if not match:
        return Capture.RETAKE
    if not confirmed:
        return Capture.CONFIRM

    model = match[1]
    with db:
        insert = db.execute(
            "INSERT INTO appliances VALUES (?, ?, ?) ON CONFLICT(home, slot) DO NOTHING",
            (home, slot, model),
        )
        if insert.rowcount:
            return Capture.SAVED
        if lookup(db, home, slot) == model:
            return Capture.REPEAT
        return Capture.CONFLICT


def lookup(db, home: str, slot: str) -> str | None:
    row = db.execute(
        "SELECT model FROM appliances WHERE home = ? AND slot = ?", (home, slot)
    ).fetchone()
    return row[0] if row else None


def evidence(db, home: str, slot: str, symptom: str) -> tuple[str, str] | None:
    """Return a citation and excerpt only for the recorded model and symptom."""
    model = lookup(db, home, slot)
    if model is None:
        return None
    return GUIDES.get((model, symptom.strip().lower()))
