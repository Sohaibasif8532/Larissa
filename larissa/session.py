from contextlib import contextmanager
from datetime import date
from uuid import uuid4

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from .graph import build
from .memory import inventory
from .retrieval import Index


class Session:
    def __init__(self, store, saver):
        self.store = store
        self.graph = build(store, saver)
        self.index = Index()

    def scan(self, home, slot, scan):
        ticket = uuid4().hex
        state = dict(home=home, slot=slot, candidate=scan.candidate(), status="new")
        return self._run(ticket, state)

    def resume(self, ticket, approve):
        config = {"configurable": {"thread_id": ticket}}
        if self.graph.get_state(config).next != ("confirm",):
            raise ValueError("No pending scan")
        return self._run(ticket, Command(resume=approve))

    def _run(self, ticket, value):
        config = {"configurable": {"thread_id": ticket}}
        events = [
            next(iter(step))
            for step in self.graph.stream(value, config, stream_mode="updates")
        ]
        snapshot = self.graph.get_state(config)
        return dict(
            ticket=ticket,
            status=snapshot.values["status"],
            model=snapshot.values["candidate"],
            trace=events,
        )

    def ask(self, home, slot, question):
        model = self.store.find(home, slot)
        hit = self.index.search(model, question)
        if not hit:
            return {"model": model, "citation": None, "answer": "No matching passage"}
        return {
            "model": model,
            "citation": f"{model} §{hit.section}",
            "answer": hit.text,
        }


@contextmanager
def session(folder, postgres=None):
    folder.mkdir(exist_ok=True, parents=True)
    with (
        inventory(folder / "home.db", postgres) as store,
        SqliteSaver.from_conn_string(str(folder / "state.db")) as saver,
    ):
        yield Session(store, saver)


def reminder(today: date, expiry: date | None, *, consent: bool, issue_open: bool):
    """Illustrative policy using an externally supplied inclusive end date."""
    if consent and issue_open and expiry and today <= expiry:
        return "Check warranty terms before paying for repair."
    return None
