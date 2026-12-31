"""Run a synthetic tour and a later lookup using separate connections."""

import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from appliances import capture, evidence, prepare


def main():
    with TemporaryDirectory() as folder:
        path = Path(folder) / "tour.db"
        fridge = ("demo-home", "kitchen-fridge")
        with closing(sqlite3.connect(path)) as db:
            prepare(db)
            for label, confirmed in [
                ("Model: K-4?", False),
                ("Model: K-42", False),
                ("Model: K-42", True),
                ("Model: K-42", True),
                ("Model: K-43", True),
            ]:
                result = capture(db, *fridge, label, confirmed=confirmed)
                print(f"{label:14} → {result.value}")

        print("\nLater, after reopening the database")
        with closing(sqlite3.connect(path)) as db:
            for symptom in ("click", "rattle"):
                hit = evidence(db, *fridge, symptom)
                answer = " — ".join(hit) if hit else "No matching passage"
                print(f"{symptom:14} → {answer}")


if __name__ == "__main__":
    main()
