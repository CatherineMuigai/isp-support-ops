import sqlite3
import unittest
from contextlib import closing

from report import DEFAULT_SNAPSHOT, ROOT, load_data, metric_row, render_report, snapshot


class SupportReportTests(unittest.TestCase):
    def setUp(self):
        self.rows = snapshot(DEFAULT_SNAPSHOT)
        self.tickets = {row["ticket_id"]: row for row in self.rows}

    def test_first_reply_metrics_keep_unanswered_tickets_in_scope(self):
        self.assertEqual(
            metric_row("All priorities", self.rows),
            ("All priorities", 11, 5, 5, 1, "50%", "20"),
        )
        untouched = self.tickets["ISP-005"]
        self.assertIsNone(untouched["first_reply"])
        self.assertEqual(untouched["reply_result"], "Missed")
        self.assertEqual(untouched["contact_due"], "2026-12-03 11:00")

    def test_automatic_update_does_not_reset_the_contact_clock(self):
        portal = self.tickets["ISP-004"]
        self.assertEqual(portal["technical_owner"], "Portal Engineering")
        self.assertEqual(portal["last_message"], "2026-12-03 09:40")
        self.assertEqual(portal["contact_due"], "2026-12-03 11:40")
        self.assertEqual(portal["contact_status"], "Overdue")

    def test_snapshot_does_not_use_later_tickets_or_replies(self):
        self.assertNotIn("ISP-012", self.tickets)
        self.assertIsNone(self.tickets["ISP-011"]["first_reply"])
        later = {row["ticket_id"]: row for row in snapshot("2026-12-03 12:15")}
        self.assertIn("ISP-012", later)
        self.assertEqual(later["ISP-011"]["reply_minutes"], 50)
        self.assertEqual(later["ISP-011"]["contact_status"], "Upcoming")

    def test_closing_without_reply_marks_a_miss_and_removes_contact(self):
        closed = self.tickets["ISP-008"]
        self.assertEqual(closed["status"], "Closed")
        self.assertEqual(closed["reply_result"], "Missed")
        self.assertIsNone(closed["next_contact"])

    def test_reply_at_deadline_meets_target(self):
        with closing(sqlite3.connect(":memory:")) as database:
            database.row_factory = sqlite3.Row
            load_data(database, ROOT / "data")
            database.execute(
                "INSERT INTO events VALUES (?, ?, ?, ?, ?)",
                ("ISP-005", "2026-12-03 11:00", "reply", "", "Test reply at the deadline"),
            )
            query = (ROOT / "snapshot.sql").read_text(encoding="utf-8")
            rows = database.execute(query, {"as_of": "2026-12-03 11:00"})
            tickets = {row["ticket_id"]: row for row in rows}
        self.assertEqual(tickets["ISP-005"]["reply_result"], "Met")
        self.assertEqual(tickets["ISP-005"]["reply_minutes"], 60)

    def test_no_reply_at_the_deadline_is_due_now(self):
        tickets = {
            row["ticket_id"]: row
            for row in snapshot("2026-12-03 11:30")
        }
        self.assertEqual(tickets["ISP-011"]["contact_status"], "Due now")
        self.assertEqual(tickets["ISP-011"]["reply_result"], "Missed")

    def test_sample_matches_report(self):
        sample = (ROOT / "sample" / "shift-report.md").read_text(encoding="utf-8")
        self.assertEqual(sample, render_report(self.rows, DEFAULT_SNAPSHOT))


if __name__ == "__main__":
    unittest.main()
