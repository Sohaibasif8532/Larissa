"""Evaluate citations and abstentions separately."""

import json
from pathlib import Path

from larissa.retrieval import Index


def main():
    index = Index()
    cases = json.loads(Path(__file__).with_name("cases.json").read_text())
    failures = []
    totals = {"citation": 0, "abstention": 0}
    for model, question, expected in cases:
        hit = index.search(model, question)
        actual = f"{hit.model} §{hit.section}" if hit else None
        if actual != expected:
            failures.append((model, question, expected, actual))
        else:
            totals["citation" if expected else "abstention"] += 1
    print(json.dumps({"cases": len(cases), "passed": totals, "failures": failures}))
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
