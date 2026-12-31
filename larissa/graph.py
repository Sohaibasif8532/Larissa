"""Keep raw OCR outside checkpoints and bind approval to a single candidate."""

from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt


class Tour(TypedDict):
    home: str
    slot: str
    candidate: str | None
    status: str


def build(store, saver):
    def inspect(state):
        return {"status": "confirm" if state["candidate"] else "retake"}

    def confirm(state):
        answer = interrupt({"slot": state["slot"], "model": state["candidate"]})
        return {"status": "approved" if answer is True else "rejected"}

    def persist(state):
        return {
            "status": store.record(state["home"], state["slot"], state["candidate"])
        }

    graph = StateGraph(Tour)
    graph.add_node("inspect", inspect)
    graph.add_node("confirm", confirm)
    graph.add_node("persist", persist)
    graph.add_edge(START, "inspect")
    graph.add_conditional_edges(
        "inspect", lambda s: s["status"], {"confirm": "confirm", "retake": END}
    )
    graph.add_conditional_edges(
        "confirm", lambda s: s["status"], {"approved": "persist", "rejected": END}
    )
    graph.add_edge("persist", END)
    return graph.compile(checkpointer=saver)
