"""Build an offline support report from the synthetic ticket log."""

import argparse
import csv
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
DEFAULT_SNAPSHOT = "2026-12-03 12:00"
TIME_FORMAT = "%Y-%m-%d %H:%M"


def parse_time(value):
    parsed = datetime.strptime(value, TIME_FORMAT)
    if parsed.strftime(TIME_FORMAT) != value:
        raise ValueError("Use YYYY-MM-DD HH:MM in UTC.")
    return value


def read_records(path, columns, timestamp_column):
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != list(columns):
            raise ValueError(f"Unexpected header in {path.name}")
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Wrong number of columns in {path.name} line {reader.line_num}")
            try:
                parse_time(row[timestamp_column])
            except ValueError as error:
                raise ValueError(f"Invalid timestamp in {path.name} line {reader.line_num}") from error
            yield tuple(row[column].strip() for column in columns)


def load_data(database, data_dir):
    ticket_columns = ("ticket_id", "opened_at", "category", "scope", "priority", "symptom", "next_check")
    event_columns = ("ticket_id", "event_at", "event_kind", "team", "note")
    database.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
    with database:
        database.executemany(
            "INSERT INTO tickets VALUES (?, ?, ?, ?, ?, ?, ?)",
            read_records(data_dir / "tickets.csv", ticket_columns, "opened_at"),
        )
        database.executemany(
            "INSERT INTO events VALUES (?, ?, ?, ?, ?)",
            read_records(data_dir / "events.csv", event_columns, "event_at"),
        )
        invalid = database.execute(
            """
            SELECT e.ticket_id
            FROM events AS e
            JOIN tickets AS t USING (ticket_id)
            WHERE e.event_at < t.opened_at
               OR EXISTS (
                   SELECT 1 FROM events AS previous
                   WHERE previous.ticket_id = e.ticket_id
                     AND previous.event_kind = 'resolve'
                     AND previous.event_at < e.event_at
               )
            LIMIT 1
            """
        ).fetchone()
        if invalid:
            raise ValueError(f"{invalid[0]} has an event before opening or after closure.")


def snapshot(as_of, data_dir=ROOT / "data"):
    parse_time(as_of)
    with closing(sqlite3.connect(":memory:")) as database:
        database.row_factory = sqlite3.Row
        load_data(database, data_dir)
        query = (ROOT / "snapshot.sql").read_text(encoding="utf-8")
        return database.execute(query, {"as_of": as_of}).fetchall()


def metric_row(label, rows):
    met = sum(row["reply_result"] == "Met" for row in rows)
    missed = sum(row["reply_result"] == "Missed" for row in rows)
    pending = len(rows) - met - missed
    durations = [row["reply_minutes"] for row in rows if row["reply_minutes"] is not None]
    met_rate = f"{met / (met + missed):.0%}" if met + missed else "—"
    median_reply = f"{median(durations):g}" if durations else "—"
    return label, len(rows), met, missed, pending, met_rate, median_reply


def markdown_table(headers, rows):
    def table_line(items):
        cells = [str(item).replace("|", r"\|") for item in items]
        return "| " + " | ".join(cells) + " |"

    yield table_line(headers)
    yield table_line(["---"] * len(headers))
    yield from (table_line(row) for row in rows)


def render_report(rows, as_of):
    active = [row for row in rows if row["status"] != "Closed"]
    escalated = [row for row in active if row["status"] == "Escalated"]
    overdue = [row for row in active if row["contact_status"] == "Overdue"]
    metrics = [metric_row("All priorities", rows)]
    metrics.extend(
        metric_row(priority, [row for row in rows if row["priority"] == priority])
        for priority in ("P1", "P2", "P3")
    )

    lines = [
        "# ISP support shift report",
        "",
        f"Synthetic practice tickets as of **{as_of} UTC**",
        "",
        f"**{len(active)} open** · **{len(escalated)} with specialist teams** · **{len(overdue)} overdue customer contacts**",
        "",
        "## First human reply",
        "",
        *markdown_table(
            ("Priority", "Tickets", "Met", "Missed", "Pending", "Within target", "Median reply (min)"),
            metrics,
        ),
        "",
        "Within target uses met ÷ (met + missed). Median time uses tickets with a human reply.",
        "",
        "## Active queue",
        "",
        "Sorted by priority and then deadline. All times below are UTC.",
        "Frontline Support owns customer contact while the technical owner investigates.",
        "",
        *markdown_table(
            ("Ticket", "Priority", "Technical owner", "Next contact", "Deadline", "Contact status"),
            (
                (row["ticket_id"], row["priority"], row["technical_owner"], row["next_contact"],
                 row["contact_due"], row["contact_status"])
                for row in active
            ),
        ),
        "",
        "## Specialist handoffs",
        "",
    ]
    if not escalated:
        lines.extend(["No open specialist handoffs at this snapshot.", ""])
    for row in escalated:
        lines.extend([
            f"### {row['ticket_id']} · {row['technical_owner']}",
            "",
            f"- **Evidence** — {row['evidence']}.",
            f"- **Next technical step** — {row['next_check']}.",
            f"- **Frontline contact** — {row['next_contact']} due {row['contact_due']} UTC.",
            "",
        ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--as-of", default=DEFAULT_SNAPSHOT, metavar='"YYYY-MM-DD HH:MM"')
    parser.add_argument("--output", type=Path, help="Write a UTF-8 Markdown report to this path.")
    args = parser.parse_args()
    try:
        report = render_report(snapshot(args.as_of), args.as_of)
        if args.output:
            args.output.write_text(report, encoding="utf-8", newline="\n")
        else:
            print(report, end="")
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.exit(2, f"Report error. {error}\n")


if __name__ == "__main__":
    main()
