# Larissa

**Show her around. She’ll remember.**

Larissa is a voice-and-vision home assistant that gets to know the appliances you own. During a guided home tour, she helps identify each appliance, capture its manufacturer’s label and remember its details for later conversations.

Six months later, when the refrigerator makes an unfamiliar sound, Larissa already has a starting point: the model you showed her on the tour. Rather than guessing, the reference workflow below shows how remembered identity can help find relevant, model-specific evidence.

[Run the reference app](#run-it) · [Explore the architecture](#how-it-works) · [Review the tests](test_appliances.py)

![Larissa introduces the home tour in a miniature apartment](media/tour.gif)

### One walk through your home

The guided tour turns a camera observation into structured appliance memory. Larissa asks for a clearer label when needed and confirms the model before saving it.

### Six months later

![A question about a noisy refrigerator brings back its remembered model](media/recall.gif)

The recorded model narrows the lookup to the right manual. In the illustrated example, a K–42 guide mentions a click before ice drops; that is useful evidence, not a diagnosis. When the evidence does not support an answer, the assistant abstains.

![A question passes through remembered appliance identity to a model-specific cited passage, or no evidence when unmatched](media/lookup.gif)

### Before you even ask

![Illustration of a proposed phone alert about possible warranty coverage](media/warranty.gif)

A planned product extension is proactive warranty assistance. With permission, an unresolved issue and verified warranty dates, Larissa could suggest checking eligibility before a resident pays for a repair. The example contains a deterministic consent-and-expiry policy, not a live warranty service.

## Engineering notes

Larissa is a client engineering project for a US client. The private implementation includes guided voice/camera interaction, LangGraph orchestration, structured appliance records and PostgreSQL/pgvector support. The client work included real-device testing. Full model-specific manual retrieval and proactive warranty assistance were roadmap work in the branch reviewed.

**This repository is an independently developed reference implementation using synthetic household data.** It is not the proprietary client codebase or a claim that the real product has shipped every capability shown. The reference implements the capture, approval, memory and evidence lookup workflow using real LangGraph and persistence; its OCR, caption voice and manual data are simulated. No live camera, paid model calls, patient or household data, or client credentials are included.

## Run it

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/). The example runs without API keys after dependencies are installed.

```sh
uv sync --locked
uv run --locked python demo.py
uv run --locked python -m pytest -q
uv run --locked python -m evaluations.replay
```

The demo simulates a low-confidence scan, confirms a second scan, writes the appliance, closes and reopens persistent state, then retrieves a cited passage or abstains. [Inspect the complete trace](examples/trace.jsonl).

To explore the local API and interactive OpenAPI docs:

```sh
uv run --locked uvicorn larissa.api:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000/docs>. See [the API walkthrough](docs/walkthrough.md) for request examples. This service is a loopback-only synthetic sandbox; it does not implement authentication and must not be exposed publicly.

## How it works

```mermaid
flowchart LR
    A[Simulated OCR] --> B{Validate model and confidence}
    B -->|Unclear| C[Request retake]
    B -->|Valid| D[LangGraph checkpoint / resident approval]
    D -->|Reject| E[Discard]
    D -->|Approve| F[Inventory / unique home + slot]
    F -->|Existing model differs| G[Conflict, no overwrite]
    F -->|Saved or repeated| H[Remembered appliance]
    I[Later question] --> H
    H --> J[Model-filtered sparse vector search]
    J -->|Relevant| K[Cited excerpt]
    J -->|No match or ambiguous| L[Abstain]
```

| Layer | Implementation |
| --- | --- |
| Capture | [Pydantic scan boundary](larissa/vision.py), confidence gate, strict synthetic model format |
| Orchestration | [LangGraph state machine](larissa/graph.py), interrupt/resume, SQLite checkpoints |
| Memory | [Repository](larissa/memory.py), [SQL schema](migrations/001_inventory.sql), idempotent and conflict-safe writes; SQLite default with optional PostgreSQL |
| Retrieval | [Inspectable sparse-vector index](larissa/retrieval.py), model filter, cosine threshold, ambiguity abstention and citations |
| API / voice | [FastAPI routes](larissa/api.py), JSON validation, [streaming caption adapter](larissa/voice.py) |
| Observability | [Session trace](larissa/session.py), [deterministic replay](demo.py), [evaluation fixtures](evaluations/cases.json) |
| CI | [Reference checks](.github/workflows/checks.yml), pytest, retrieval replay, trace comparison and lint |

## Reliability, not just a demo

The public tests exercise invalid and ambiguous model labels, low-confidence retries, persisted human approval, repeat writes, conflicts, household-scoped lookups, missing documents, API input validation and consent/expiry conditions. The separate retrieval suite checks citations and abstentions. See the [runbook](docs/walkthrough.md) for the optional PostgreSQL contract test and current verification boundaries.

The reference uses deterministic sparse vectors, not a hosted LLM or a pgvector retrieval service. The figures from historical private development are not represented as public test results.

<p align="center">
  <a href="https://sohaibasif-com.vercel.app/">
    <img src="media/sohaib-stack.png" alt="Sohaib Asif — Larissa technology stack: Claude, LangGraph, LangChain, Python, PostgreSQL, pgvector, React, Railway, CodeRabbit" width="640" />
  </a>
</p>

[Sohaib Asif](https://sohaibasif-com.vercel.app/) · [LinkedIn](https://www.linkedin.com/in/bysohaib/) · [GitHub](https://github.com/Sohaibasif8532)
