import sqlite3
import unittest

from appliances import Capture, capture, evidence, lookup, prepare


class TourTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        prepare(self.db)
        self.fridge = (self.db, "home-a", "kitchen")

    def save(self, model="K-42"):
        return capture(*self.fridge, f"Model: {model}", confirmed=True)

    def test_bad_labels_never_write(self):
        for label in ("", "Serial: K-42", "Model: K-4?", "Model: K-42\nModel: K-43"):
            with self.subTest(label=label):
                self.assertEqual(capture(*self.fridge, label, confirmed=True), Capture.RETAKE)
                self.assertIsNone(lookup(*self.fridge))

    def test_confirmation_required(self):
        self.assertEqual(capture(*self.fridge, "Model: K-42"), Capture.CONFIRM)
        self.assertIsNone(lookup(*self.fridge))

    def test_retry_is_idempotent(self):
        self.assertEqual(self.save("k-42"), Capture.SAVED)
        self.assertEqual(self.save(), Capture.REPEAT)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM appliances").fetchone(), (1,))

    def test_conflicting_model_preserves_original(self):
        self.save()
        self.assertEqual(self.save("K-43"), Capture.CONFLICT)
        self.assertEqual(lookup(*self.fridge), "K-42")

    def test_same_symptom_different_homes(self):
        self.save()
        other = (self.db, "home-b", "kitchen")
        self.assertIsNone(evidence(*other, "click"))
        capture(*other, "Model: K-43", confirmed=True)
        self.assertEqual(evidence(*other, "click")[0], "K-43 §5")
        self.assertEqual(evidence(*self.fridge, "click")[0], "K-42 §2")

    def test_no_fallback_to_another_model(self):
        self.save("K-44")
        self.assertIsNone(evidence(*self.fridge, "click"))

    def test_unknown_symptom(self):
        self.save()
        self.assertIsNone(evidence(*self.fridge, "rattle"))

    def test_blank_slot_rejected(self):
        with self.assertRaises(ValueError):
            capture(self.db, "home-a", " ", "Model: K-42", confirmed=True)
