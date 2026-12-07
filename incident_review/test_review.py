import sqlite3
import unittest

from .review import make_report, promise_summary, timing_summary
from .simulation import ROOT, load_scenario


class IncidentReviewTests(unittest.TestCase):
    def setUp(self):
        self.database = sqlite3.connect(":memory:")
        self.addCleanup(self.database.close)
        self.database.row_factory = sqlite3.Row
        load_scenario(self.database)

    def test_population_and_reply_denominators(self):
        rows = self.database.execute("SELECT * FROM ticket_timing").fetchall()
        linked = [row for row in rows if row["incident_id"] is not None]
        standalone = [row for row in rows if row["incident_id"] is None]
        self.assertEqual(timing_summary("Linked", linked), ("Linked", 76, 68, 8, "29", 53))
        self.assertEqual(timing_summary("Standalone", standalone), ("Standalone", 90, 85, 5, "22", 34))

    def test_shared_incident_exposure_is_not_multiplied_by_ticket_count(self):
        scope = self.database.execute(
            "SELECT * FROM incident_timing WHERE incident_id = 'INC-02'"
        ).fetchone()
        self.assertEqual((scope["affected_lines"], scope["area_lines"], scope["tickets"]), (138, 850, 25))
        self.assertEqual(scope["restore_minutes"], 202)
        self.assertEqual(scope["closed_tickets"], 24)

    def test_outcomes_treat_future_updates_as_pending(self):
        rows = self.database.execute("SELECT * FROM promise_outcomes").fetchall()
        daytime = [row for row in rows if row["due_band"] == "Daytime"]
        overnight = [row for row in rows if row["due_band"] == "Overnight"]
        self.assertEqual(promise_summary("Daytime", daytime), ("Daytime", 5, 4, 1, 0, 0, "80%"))
        self.assertEqual(promise_summary("Overnight", overnight), ("Overnight", 7, 1, 4, 2, 1, "14%"))
        promises = {row["promise_id"]: row for row in rows}
        self.assertEqual(promises["INC-06-P2"]["outcome"], "Pending")
        self.assertEqual(promises["INC-03-P1"]["outcome"], "On time")

    def test_cutoff_excludes_a_restore_and_subsequent_closures(self):
        incident = self.database.execute(
            "SELECT * FROM incident_timing WHERE incident_id = 'INC-06'"
        ).fetchone()
        self.assertEqual((incident["tickets"], incident["closed_tickets"]), (8, 0))
        self.assertIsNone(incident["restored_at"])
        self.assertIsNone(incident["restore_minutes"])
        self.database.execute(
            "UPDATE update_promises SET sent_at = '2026-12-01 00:00' WHERE promise_id = 'INC-06-P1'"
        )
        outcome = self.database.execute(
            "SELECT outcome FROM promise_outcomes WHERE promise_id = 'INC-06-P1'"
        ).fetchone()
        self.assertEqual(outcome["outcome"], "Unsent")

    def test_scope_keys_reject_cross_area_misassignment(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.database.execute(
                "INSERT INTO tickets VALUES ('TEST', 'INC-02', 'Area C', '2026-11-06 19:18')"
            )

    def test_generated_report_matches_sample(self):
        expected = (ROOT / "sample-review.md").read_text(encoding="utf-8")
        self.assertEqual(make_report(self.database), expected)
