"""Small, inspectable sparse vectors. Never rank across model boundaries."""

import json
import re
from collections import Counter
from pathlib import Path

from pydantic import BaseModel


class Passage(BaseModel):
    model: str
    section: str
    text: str


def embed(text):
    tokens = re.findall("[a-z]+", text.lower())
    aliases = {"clicks": "click", "clicking": "click", "humming": "hum"}
    return Counter(
        aliases.get(t, t)
        for t in tokens
        if t
        not in "a an can may the when it is my why does i hear fridge refrigerator make noise sound".split()
    )


def cosine(a, b):
    norm = sum(x * x for x in a.values()) * sum(x * x for x in b.values())
    return sum(a[k] * b[k] for k in a) / norm**0.5 if norm else 0


class Index:
    def __init__(
        self, path=Path(__file__).resolve().parents[1] / "examples/guides.json"
    ):
        self.rows = []
        for raw in json.loads(path.read_text()):
            p = Passage.model_validate(raw)
            self.rows.append((p, embed(p.text)))

    def search(self, model, question):
        query = embed(question)
        ranked = sorted(
            ((cosine(query, v), p) for p, v in self.rows if p.model == model),
            key=lambda pair: pair[0],
            reverse=True,
        )
        if not ranked or ranked[0][0] < 0.25:
            return None
        if len(ranked) > 1 and ranked[0][0] - ranked[1][0] < 0.05:
            return None
        return ranked[0][1]
