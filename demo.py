"""Scripted resident decisions. No live camera, audio or network requests."""

import json
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from larissa.session import reminder, session
from larissa.vision import Scan


def replay(folder):
    target = ("oak", "kitchen")
    with session(folder) as run:
        for confidence in (0.57, 0.98):
            scan = Scan(text="MODEL: K-42", confidence=confidence)
            result = run.scan(*target, scan)
            yield {
                "confidence": confidence,
                **{k: v for k, v in result.items() if k != "ticket"},
            }

    with session(folder) as run:
        decision = run.resume(result["ticket"], True)
        yield {
            "resident": "approved",
            "status": decision["status"],
            "trace": decision["trace"],
        }

    with session(folder) as run:
        for question in ("Why is my fridge clicking?", "Rattle?"):
            yield {
                "elapsed": "six months (simulated)",
                "question": question,
                **run.ask(*target, question),
            }
        yield {
            "proposed follow-up": reminder(
                date(2026, 7, 1), date(2026, 9, 30), consent=True, issue_open=True
            )
        }


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        for event in replay(Path(folder)):
            print(json.dumps(event, ensure_ascii=False))
