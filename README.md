# ISP support operations

When a connection issue comes in, support needs to know who should investigate and when the customer should hear from them again. This practice case turns an invented ticket log into a shift report with one queue, clear ownership, and the next action for each specialist handoff.

**[Read the 30-day incident review](incident_review/README.md)** · **[Open the sample shift report](sample/shift-report.md)** · **[Read the troubleshooting and handoff guide](triage.md)**

## What the report found

At noon UTC on 3 December 2026, 11 tickets were visible and 7 were still active. Four were with specialist teams and four needed an overdue customer contact.

- Five of the ten tickets with a known first-reply outcome met their target. One more ticket was still within its reply window. The median first reply was 20 minutes among the seven tickets that received a human response.
- Both P1 tickets had been escalated to Network Operations, yet both needed frontline contact. One needed its first reply and one needed a progress update.
- The test support portal case went to Portal Engineering. The portal returned an HTTP 503 from two approved connections while general browsing worked.

Each record is synthetic and the numbers are for practicing the workflow. For context, data services accounted for 29.2% of consumer complaints escalated to Kenya’s communications regulator in July–September 2026. Those complaints cover a broader range of issues than this exercise and use a different denominator. [Communications Authority of Kenya’s quarterly complaint summary](https://www.ca.go.ke/index.php/ca-records-strong-performance-resolving-consumer-complaints)

## Run it locally

Use Python 3.10 or newer. The standard library includes SQLite. The report uses local CSV files and runs offline.

```powershell
python report.py
python report.py --as-of "2026-12-03 12:15" --output later-report.md
python -m unittest -v
```

The default time reproduces the checked-in sample. At 12:15 UTC, the report includes the late response on ISP-011 and the ticket opened at 12:10. On a Windows setup where the launcher is installed as `py`, use `py` in place of `python`.

## How the measurements work

| Priority | Example scope | First reply | Next update |
| --- | --- | ---: | ---: |
| P1 | Several lines with likely shared loss of service | 15 min | 60 min |
| P2 | Reproducible service or test-portal issue | 30 min | 120 min |
| P3 | Localized issue or routine investigation | 60 min | 240 min |

- The first human reply is the earliest logged `reply` or `update`. An automated acknowledgement, an inbound message, and an internal escalation never reset a customer-contact clock.
- The reply clock starts at intake. A recorded reply at the deadline meets the target. An unanswered ticket with time remaining is pending. An unanswered ticket at the deadline or closed without a reply counts as missed.
- The next update is due one interval after the last human message. An open ticket without a message is still due for its first reply. At the exact deadline, the queue says **Due now**. It says **Overdue** once the deadline has passed.
- First-reply target attainment divides met by both known outcomes. Median time uses replies received by the snapshot, including late ones. Show both figures because the median alone leaves unanswered tickets out.
- Clocks use elapsed minutes in UTC. The exercise assumes one intake and one final closure per ticket, fixed priorities, and no business-hour pauses. Multiple handoffs are allowed and the most recent sets the technical owner. Overdue contacts count a point-in-time queue, so they cannot tell us how many past updates were late.

## Read the SQL

`data/tickets.csv` holds intake details and the next technical check. `data/events.csv` holds timestamped activity. [schema.sql](schema.sql) loads the records as two related tables with key and event-type constraints. [snapshot.sql](snapshot.sql) filters events at the reporting time, calculates deadlines, and uses a window function to find the most recent specialist assignment. [report.py](report.py) formats the results as Markdown.

To inspect the same results in Python, start `python` in this folder and enter:

```python
from report import snapshot
rows = snapshot("2026-12-03 12:00")
[(r["ticket_id"], r["next_contact"]) for r in rows if r["contact_status"] == "Overdue"]
```

A standalone SQL check for events affecting the human-response metric:

```sql
SELECT ticket_id, MIN(event_at) AS first_human_reply
FROM events
WHERE event_kind IN ('reply', 'update')
  AND event_at <= '2026-12-03 12:00'
GROUP BY ticket_id
ORDER BY ticket_id;
```

It returns seven tickets. The left join in the actual report also keeps tickets that have no human reply. That is how the report catches tickets like ISP-005, where the automatic receipt came early but the customer was still waiting.
