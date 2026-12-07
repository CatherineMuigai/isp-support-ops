# ISP incident review

**Which problems need a change in the next shift, and which numbers tell us if it helped?** This 30-day case uses six invented network incidents and 166 practice tickets. It expands the [single-shift demo](../README.md) into a review of customer communications and restoration.

[Open the generated incident report](sample-review.md)

## Decision

Try assigning a primary and backup owner for customer updates at the evening handoff. In the simulation, **1 of 7 overnight promises was kept on time**, compared with **4 of 5 daytime promises**. Two overnight promises were still unsent at cutoff. The counts are small and the scenario is designed for practice, so use the gap to choose a process to test.

At each handoff, the incoming owner accepts outstanding promises and their deadlines. The technical owner can focus on restoration while the update owner sends the agreed message, including when there is still no confirmed cause. In the next review, look for a larger share sent on time and fewer unsent promises. Keep the counts next to each rate so a quiet night stays visible. [Google SRE Workbook, Incident Response](https://sre.google/workbook/incident-response/) · [Atlassian incident communication guidance](https://support.atlassian.com/statuspage/docs/incident-communication-tips)

## One incident to walk through

INC-02 represents a shared loss of service across two areas. It affected 138 of the 850 active lines in those areas and generated 25 linked tickets. It took **202 minutes** to record service restored. One linked support ticket remained open at the end of the month.

| UTC | What happened |
| --- | --- |
| 6 Nov 19:15 | Incident opened after reports from both areas |
| 6 Nov 19:50 | First update due. It was sent 18 minutes late |
| 6 Nov 20:55 | Second update due. No send was recorded |
| 6 Nov 21:50 | Third update due. It was sent 16 minutes late |
| 6 Nov 22:37 | Restoration recorded |

A shift lead could ask the next team to check the remaining support ticket with the customer and record the outcome. The incident can show restored while a ticket still needs confirmation.

## Reproduce the analysis

From the root of the ISP project, use Python 3.10 or newer:

```powershell
python -m incident_review.review
python -m incident_review.review --output incident_review/sample-review.md
python -m unittest -v
```

[scenario.json](scenario.json) contains dates, affected line counts, and incident timelines. Each update is recorded as three minute offsets from incident opening, for when it was promised, due, and sent. A `null` send means none was recorded. [simulation.py](simulation.py) generates the ticket intake, event history, and separate stand-alone ticket volume from repeatable patterns. [review.sql](review.sql) defines the tables and views. [review.py](review.py) calculates the remaining summary statistics and writes the report. The same inputs produce the same report offline.

## Counting rules

- **Tickets.** Include tickets opened from 1 November 00:00 through the end of 30 November UTC. At least two tickets can point to the same incident. First-reply statistics use human replies recorded before the cutoff. The response count shows how many tickets the median and 90th percentile actually describe.
- **Promises.** A promise is one incident-level customer update commitment. Group it by its due time in East Africa Time. The on-time denominator is all promises due in the review window. A later deadline remains pending. A send after the cutoff is invisible to this review.
- **Impact.** Sum the scenario's distinct affected-line counts within the areas tagged on one incident. Divide by the assumed fixed active lines in those areas. Count tickets and lines separately since several contacts can come from one line. Counting unique lines across the whole month would require identifiers to deduplicate repeated outages.
- **Restoration and closure.** Compare a confirmed incident restoration event with the incident opening time. A post-cutoff restoration is still unresolved in the report. Ticket closure is a separate event with a separate count.

The delays were built into the practice scenario. A real review could investigate why deadlines were missed using incident records and staff handoffs.
