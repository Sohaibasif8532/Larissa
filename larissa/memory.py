import sqlite3
from contextlib import contextmanager
from pathlib import Path

SCHEMA = Path(__file__).resolve().parents[1] / "migrations/001_inventory.sql"


class Inventory:
    def __init__(self, connection, marker="?"):
        self.db = connection
        self.marker = marker
        self.db.execute(SCHEMA.read_text())
        self.db.commit()

    def find(self, home, slot):
        key = self.marker
        row = self.db.execute(
            f"SELECT model FROM inventory WHERE home={key} AND slot={key}",
            (home, slot),
        ).fetchone()
        return row[0] if row else None

    def record(self, home, slot, model):
        if not all(s.strip() for s in (home, slot, model)):
            raise ValueError("Missing identity")
        key = self.marker
        try:
            inserted = self.db.execute(
                f"INSERT INTO inventory VALUES ({key},{key},{key}) ON CONFLICT(home,slot) DO NOTHING",
                (home, slot, model),
            ).rowcount
            previous = self.find(home, slot)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
        if inserted:
            return "saved"
        return "repeat" if previous == model else "conflict"


@contextmanager
def inventory(path, postgres=None):
    if postgres:
        import psycopg

        db = psycopg.connect(postgres, autocommit=True)
    else:
        db = sqlite3.connect(path)
    try:
        yield Inventory(db, "%s" if postgres else "?")
    finally:
        db.close()
