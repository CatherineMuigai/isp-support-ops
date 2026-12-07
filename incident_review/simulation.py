"""Load a fixed practice scenario into SQLite without external data."""

import json
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FORMAT = "%Y-%m-%d %H:%M"


def timestamp(value):
    return value.strftime(FORMAT)


def minutes(after):
    return timedelta(minutes=after)


def add_ticket(database, ticket_id, incident_id, area, opened, reply_after, close_at):
    database.execute(
        "INSERT INTO tickets VALUES (?, ?, ?, ?)",
        (ticket_id, incident_id, area, timestamp(opened)),
    )
    events = [(ticket_id, "auto_ack", timestamp(opened + minutes(1)))]
    if reply_after is not None:
        events.append((ticket_id, "human_reply", timestamp(opened + minutes(reply_after))))
    if close_at is not None:
        events.append((ticket_id, "close", timestamp(close_at)))
    database.executemany("INSERT INTO ticket_events VALUES (?, ?, ?)", events)


def load_scenario(database):
    scenario = json.loads((ROOT / "scenario.json").read_text(encoding="utf-8"))
    start = datetime.strptime(scenario["period_start_utc"], FORMAT)
    end = datetime.strptime(scenario["period_end_utc"], FORMAT)
    line_counts = scenario["active_lines"]
    database.executescript((ROOT / "review.sql").read_text(encoding="utf-8"))
    with database:
        database.execute("INSERT INTO review_window VALUES (?, ?)", (timestamp(start), timestamp(end)))
        database.executemany("INSERT INTO areas VALUES (?, ?)", line_counts.items())

        for number, incident in enumerate(scenario["incidents"], start=1):
            code = incident["id"]
            opened = datetime.strptime(incident["opened_at"], FORMAT)
            restore_after = incident["restore_after_min"]
            restored = opened + minutes(restore_after)
            database.execute(
                "INSERT INTO incidents VALUES (?, ?, ?)", (code, timestamp(opened), incident["symptom"])
            )
            database.execute(
                "INSERT INTO incident_events VALUES (?, ?, 'restore')", (code, timestamp(restored))
            )
            for index, (made, due, sent) in enumerate(incident["updates"], start=1):
                database.execute(
                    "INSERT INTO update_promises VALUES (?, ?, ?, ?, ?)",
                    (f"{code}-P{index}", code, timestamp(opened + minutes(made)),
                     timestamp(opened + minutes(due)),
                     timestamp(opened + minutes(sent)) if sent is not None else None),
                )
            for area_number, scope in enumerate(incident["areas"], start=1):
                area = scope["id"]
                if scope["affected_lines"] > line_counts[area]:
                    raise ValueError(f"{code} lists more affected than active lines in {area}.")
                database.execute(
                    "INSERT INTO incident_scope VALUES (?, ?, ?)", (code, area, scope["affected_lines"])
                )
                for index in range(scope["tickets"]):
                    created = opened + minutes((area_number * 5 + index * 3) % restore_after)
                    ticket_id = f"{code}-A{area_number}-{index + 1:02d}"
                    reply_after = 4 + (index * 9 + number * 7) % 55
                    if (index + number) % 13 == 0:
                        add_ticket(database, ticket_id, code, area, created, None, None)
                        continue
                    close_base = max(restored, created + minutes(reply_after))
                    add_ticket(database, ticket_id, code, area, created, reply_after,
                               close_base + minutes(10 + index * 3))

        # Add stand-alone support volume so linked tickets have a comparison group.
        area_names = tuple(line_counts)
        for day in range((end - start).days):
            for index in range(2 + day % 3):
                area = area_names[(day + index) % len(area_names)]
                opened = start + timedelta(days=day, hours=(day * 5 + index * 7) % 24,
                                           minutes=(day * 7 + index * 11) % 60)
                ticket_id = f"SUP-{day + 1:02d}-{index + 1}"
                if (day + 3 * index) % 19 == 0:
                    add_ticket(database, ticket_id, None, area, opened, None, None)
                    continue
                reply_after = 3 + (day * 11 + index * 5) % 34
                add_ticket(database, ticket_id, None, area, opened, reply_after,
                           opened + minutes(reply_after + 18 + day % 25))
