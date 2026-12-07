"""Report support and incident performance from a synthetic 30-day scenario."""

import argparse
import sqlite3
from collections import Counter
from contextlib import closing
from math import ceil
from pathlib import Path
from statistics import median

from report import markdown_table

from .simulation import load_scenario


def timing_summary(label, tickets):
    reply_minutes = sorted(row["reply_minutes"] for row in tickets if row["reply_minutes"] is not None)
    replied = len(reply_minutes)
    return (
        label, len(tickets), replied, len(tickets) - replied,
        f"{median(reply_minutes):g}" if replied else "—",
        reply_minutes[ceil(0.90 * replied) - 1] if replied else "—",
    )


def promise_summary(label, outcomes):
    counts = Counter(row["outcome"] for row in outcomes)
    due = len(outcomes) - counts["Pending"]
    return (
        label, due, counts["On time"], counts["Late"], counts["Unsent"], counts["Pending"],
        f'{counts["On time"] / due:.0%}' if due else "—",
    )


def make_report(database):
    window = database.execute("SELECT * FROM review_window").fetchone()
    tickets = database.execute("SELECT * FROM ticket_timing").fetchall()
    incidents = database.execute("SELECT * FROM incident_timing ORDER BY incident_id").fetchall()
    promises = database.execute("SELECT * FROM promise_outcomes").fetchall()
    count_restored = sum(row["restored_at"] is not None for row in incidents)
    linked = [row for row in tickets if row["incident_id"] is not None]
    standalone = [row for row in tickets if row["incident_id"] is None]
    update_summary = [
        promise_summary(band, [row for row in promises if row["due_band"] == band])
        for band in ("Daytime", "Overnight")
    ]

    lines = [
        "# ISP incident review",
        "",
        f"**30-day synthetic scenario** · {window['start_utc']} to {window['end_utc']} UTC, end excluded",
        "",
        f"**{len(tickets)} tickets** · **{len(linked)} incident-linked tickets** · "
        f"**{count_restored} of {len(incidents)} incidents restored by cutoff**",
        "",
        "**Decision to test.** Put a named update owner and backup on incidents with an overnight deadline. "
        "At handoff, have the incoming owner confirm each open promise and its deadline. Track the share "
        "sent on time and the count left unsent through the next review period.",
        "",
        "## Promised updates",
        "",
        "Daytime deadlines fall from 08:00 through 19:59 East Africa Time. Overnight is the remaining period.",
        "",
        *markdown_table(
            ("Deadline", "Due", "On time", "Sent late", "Unsent at cutoff", "Pending after cutoff", "On-time rate"),
            [*update_summary, promise_summary("All", promises)],
        ),
        "",
        "Each promised update is one obligation. A send exactly at the deadline is on time. "
        "The denominator is promises due during the review. Pending promises stay visible.",
        "",
        "## First human reply",
        "",
        *markdown_table(
            ("Ticket group", "Tickets", "Replied", "Unanswered", "Median (min)", "P90 (min)"),
            [
                timing_summary("Incident-linked", linked),
                timing_summary("Standalone", standalone),
                timing_summary("All", tickets),
            ],
        ),
        "",
        "Reply timings use human replies visible at the cutoff. Unanswered tickets stay in the counts. "
        "P90 uses the observed value at rank ceiling(0.9 × replies) after sorting.",
        "",
        "## Restoration and ticket closure",
        "",
        *markdown_table(
            ("Incident", "Symptom", "Affected lines", "Active lines in affected areas",
             "Affected share", "Minutes to restore", "Linked tickets", "Still open at cutoff"),
            (
                (row["incident_id"], row["symptom"], row["affected_lines"], row["area_lines"],
                 f'{row["affected_lines"] / row["area_lines"]:.1%}',
                 row["restore_minutes"] if row["restore_minutes"] is not None else "Unrestored",
                 row["tickets"], row["tickets"] - row["closed_tickets"])
                for row in incidents
            ),
        ),
        "",
        "Line counts describe each incident. An active line can appear in more than one incident, "
        "so the affected counts cannot be added to estimate unique lines. Restoration comes from "
        "the incident event. Ticket closure is measured separately from each ticket's activity.",
        "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write a UTF-8 Markdown report to this path.")
    args = parser.parse_args()
    try:
        with closing(sqlite3.connect(":memory:")) as database:
            database.row_factory = sqlite3.Row
            load_scenario(database)
            report = make_report(database)
        if args.output:
            args.output.write_text(report, encoding="utf-8", newline="\n")
        else:
            print(report, end="")
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.exit(2, f"Report error. {error}\n")


if __name__ == "__main__":
    main()
