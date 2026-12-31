import os
from datetime import date
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from demo import replay
from larissa.api import create_app
from larissa.session import reminder, session
from larissa.vision import Scan

FRIDGE = ("oak", "kitchen")
GOOD = Scan(text="Model: K-42", confidence=0.9)


@pytest.mark.parametrize(
    "text", ["", "Serial: K-42", "Model: K-4?", "Model: K-42\nModel: K-43"]
)
def test_malformed_scan(text):
    assert Scan(text=text, confidence=1).candidate() is None


def test_low_confidence(tmp_path):
    with session(tmp_path) as run:
        result = run.scan(*FRIDGE, GOOD.model_copy(update={"confidence": 0.89}))
        assert result["status"] == "retake"
        with pytest.raises(ValueError):
            run.resume(result["ticket"], True)


def test_reject_after_restart(tmp_path):
    with session(tmp_path) as run:
        result = run.scan(*FRIDGE, GOOD)
        assert run.store.find(*FRIDGE) is None
    with session(tmp_path) as run:
        assert run.resume(result["ticket"], False)["status"] == "rejected"
        assert run.store.find(*FRIDGE) is None


@pytest.mark.parametrize("backend", ["sqlite", "postgres"])
def test_inventory_contract(tmp_path, backend):
    url = None
    if backend == "postgres":
        url = os.getenv("LARISSA_TEST_POSTGRES")
        if not url:
            pytest.skip("Set LARISSA_TEST_POSTGRES to a disposable database")
    target = (uuid4().hex, "kitchen")
    with session(tmp_path, url) as run:
        for model, expected in [
            ("K-42", "saved"),
            ("K-42", "repeat"),
            ("K-43", "conflict"),
        ]:
            ticket = run.scan(*target, Scan(text=f"MODEL: {model}", confidence=1))[
                "ticket"
            ]
            assert run.resume(ticket, True)["status"] == expected
        assert run.store.find(*target) == "K-42"
        with pytest.raises(ValueError):
            run.store.record(target[0], " ", "K-42")


def test_isolated_retrieval(tmp_path):
    with session(tmp_path) as run:
        run.store.record(*FRIDGE, "K-42")
        assert run.ask("elm", "kitchen", "click")["citation"] is None
        run.store.record("elm", "kitchen", "K-43")
        assert run.ask("elm", "kitchen", "click")["citation"] == "K-43 §5"
        assert run.ask(*FRIDGE, "clicking")["citation"] == "K-42 §2"
        assert run.ask("oak", "garage", "click")["citation"] is None


def test_unknown_model(tmp_path):
    with session(tmp_path) as run:
        run.store.record(*FRIDGE, "K-44")
        assert run.ask(*FRIDGE, "click")["citation"] is None


def test_api(tmp_path):
    client = TestClient(create_app(tmp_path))
    target = dict(home="oak", slot="kitchen")
    ticket = client.post("/scans", json={**target, "scan": GOOD.model_dump()}).json()[
        "ticket"
    ]
    url = f"/scans/{ticket}/decision"
    assert client.post(url, json={"approve": "true"}).status_code == 422
    assert client.post(url, json={"approve": True}).json()["status"] == "saved"
    assert client.post(url, json={"approve": True}).status_code == 409
    query = {**target, "question": "click"}
    hit = client.post("/ask", json=query).json()
    assert hit["citation"] == "K-42 §2"
    assert client.post("/captions", json=query).text.strip() == hit["answer"]


@pytest.mark.parametrize(
    "expiry,consent,issue,show",
    [
        (None, True, True, False),
        (1, True, True, False),
        (2, True, True, True),
        (3, False, True, False),
        (3, True, False, False),
    ],
)
def test_reminder(expiry, consent, issue, show):
    until = date(2026, 1, expiry) if expiry else None
    assert (
        bool(reminder(date(2026, 1, 2), until, consent=consent, issue_open=issue))
        == show
    )


def test_replay(tmp_path):
    retake, confirm, saved, answer, unknown, followup = list(replay(tmp_path))
    assert [s["status"] for s in (retake, confirm, saved)] == [
        "retake",
        "confirm",
        "saved",
    ]
    assert answer["citation"] == "K-42 §2"
    assert unknown["citation"] is None
    assert followup["proposed follow-up"]


def test_approval_is_bound_to_original_candidate(tmp_path):
    with session(tmp_path) as run:
        first = run.scan(*FRIDGE, GOOD)
        second = run.scan(*FRIDGE, Scan(text="Model: K-43", confidence=0.98))
        assert run.resume(second["ticket"], False)["status"] == "rejected"
        assert run.resume(first["ticket"], True)["status"] == "saved"
        assert run.store.find(*FRIDGE) == "K-42"
        with pytest.raises(ValueError):
            run.resume(first["ticket"], True)


def test_distinct_appliances_and_raw_label_not_checkpointed(tmp_path):
    with session(tmp_path) as run:
        raw = Scan(text="MODEL: K-42\nSERIAL: synthetic-secret", confidence=0.99)
        result = run.scan("oak", "garage-fridge", raw)
        assert run.resume(result["ticket"], True)["status"] == "saved"
        assert run.store.find("oak", "kitchen") is None
        result = run.scan("oak", "kitchen", GOOD)
        assert run.resume(result["ticket"], True)["status"] == "saved"
        assert run.store.find("oak", "garage-fridge") == "K-42"
    assert b"synthetic-secret" not in (tmp_path / "state.db").read_bytes()
    assert b"synthetic-secret" not in (tmp_path / "home.db").read_bytes()


def test_invalid_target_and_unknown_ticket(tmp_path):
    client = TestClient(create_app(tmp_path))
    assert (
        client.post(
            "/scans",
            json={"home": "../other", "slot": "fridge", "scan": GOOD.model_dump()},
        ).status_code
        == 422
    )
    assert (
        client.post("/scans/unknown/decision", json={"approve": True}).status_code
        == 409
    )
