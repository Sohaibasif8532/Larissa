# Reference walkthrough

## Read the trace

`uv run --locked python demo.py` emits the six deterministic JSON lines in `examples/trace.jsonl`. Ticket IDs are intentionally excluded from the fixture. The time jump is explicit simulation, not elapsed wall-clock time.

- OCR confidence 57% → retake; no model is stored.
- OCR confidence 98% → interrupt; the resident sees the exact proposed model.
- After restart, resume that specific ticket with approval → record saved under home + slot.
- Ask about clicking → evidence from the synthetic K–42 guide, section 2.
- Ask about rattling → no evidence; the index abstains instead of filling the gap.
- Supply consent, an unresolved issue and an inclusive expiry date → a suggested warranty follow-up. No notification is sent or warranty provider contacted.

## Local API

Run `uv run --locked uvicorn larissa.api:app --host 127.0.0.1 --port 8000`. Only use invented labels and household IDs. The OpenAPI page at `/docs` is interactive.

1. `POST /scans`:
   ```json
   {"home":"oak","slot":"kitchen-fridge","scan":{"text":"Model: K-42","confidence":0.98}}
   ```
2. Copy the `ticket` from the response. `POST /scans/{ticket}/decision` with `{"approve":true}`. Reject with `false`; an already resolved ticket returns HTTP 409.
3. `POST /ask` with `{"home":"oak","slot":"kitchen-fridge","question":"Why is my fridge clicking?"}`. A matched response returns a model, citation and excerpt; an unmatched response has a null citation.
4. `POST /captions` with the same question to stream the excerpt as plain-text word chunks. This is intentionally a mock boundary, not text-to-speech.

## PostgreSQL contract

The default runtime is SQLite for reproducibility. The same inventory interface can target a disposable PostgreSQL instance; LangGraph's checkpointer is still SQLite. There is no pgvector server in this reference.

On an environment with Docker and available local sockets:

```sh
export POSTGRES_PASSWORD='choose-a-local-test-password'
docker compose up -d --wait db
uv sync --locked --group postgres
export LARISSA_TEST_POSTGRES="postgresql://postgres:${POSTGRES_PASSWORD}@127.0.0.1:55432/tour"
uv run --locked --group postgres python -m pytest -q
```

Use a disposable local database only. The test inserts a random synthetic house identity. Stop the container with `docker compose down` when done. GitHub Actions uses its own ephemeral PostgreSQL service, not a hosted or client database.

## Reproducibility and boundaries

- `uv sync --locked` resolves the checked-in dependency lock. No provider keys or network calls at inference time.
- `uv run --locked python -m evaluations.replay` reports matching citations and safe abstentions separately. Fixtures are small and deterministic, not a benchmark of language-model reasoning.
- The API has no authentication; IDs are caller-provided. Household-scoped queries are not a security guarantee for a public multi-tenant deployment.
- The logs contain only node names and synthetic model IDs; raw label text is not checkpointed. Do not feed real household data to this example.
- The deterministic reference is not a clinical or appliance diagnostic. It quotes synthetic passages and declines unsupported questions.
- The two engineering GIFs were rendered from the checked-in example trace. Regenerate with Pillow, DM Sans and Fraunces font file paths using `python docs/render.py /path/to/DM-Sans.ttf /path/to/Fraunces.ttf` from the repository root.
