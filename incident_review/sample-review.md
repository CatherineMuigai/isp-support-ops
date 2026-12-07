# ISP incident review

**30-day synthetic scenario** · 2026-11-01 00:00 to 2026-12-01 00:00 UTC, end excluded

**166 tickets** · **76 incident-linked tickets** · **5 of 6 incidents restored by cutoff**

**Decision to test.** Put a named update owner and backup on incidents with an overnight deadline. At handoff, have the incoming owner confirm each open promise and its deadline. Track the share sent on time and the count left unsent through the next review period.

## Promised updates

Daytime deadlines fall from 08:00 through 19:59 East Africa Time. Overnight is the remaining period.

| Deadline | Due | On time | Sent late | Unsent at cutoff | Pending after cutoff | On-time rate |
| --- | --- | --- | --- | --- | --- | --- |
| Daytime | 5 | 4 | 1 | 0 | 0 | 80% |
| Overnight | 7 | 1 | 4 | 2 | 1 | 14% |
| All | 12 | 5 | 5 | 2 | 1 | 42% |

Each promised update is one obligation. A send exactly at the deadline is on time. The denominator is promises due during the review. Pending promises stay visible.

## First human reply

| Ticket group | Tickets | Replied | Unanswered | Median (min) | P90 (min) |
| --- | --- | --- | --- | --- | --- |
| Incident-linked | 76 | 68 | 8 | 29 | 53 |
| Standalone | 90 | 85 | 5 | 22 | 34 |
| All | 166 | 153 | 13 | 25 | 45 |

Reply timings use human replies visible at the cutoff. Unanswered tickets stay in the counts. P90 uses the observed value at rank ceiling(0.9 × replies) after sorting.

## Restoration and ticket closure

| Incident | Symptom | Affected lines | Active lines in affected areas | Affected share | Minutes to restore | Linked tickets | Still open at cutoff |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INC-01 | Intermittent loss of service | 53 | 500 | 10.6% | 80 | 9 | 0 |
| INC-02 | Shared loss of service across two areas | 138 | 850 | 16.2% | 202 | 25 | 1 |
| INC-03 | Resolver timeouts across several lines | 26 | 275 | 9.5% | 57 | 7 | 0 |
| INC-04 | Repeated drops after a brief recovery | 79 | 350 | 22.6% | 146 | 21 | 1 |
| INC-05 | Localized loss of service | 32 | 500 | 6.4% | 44 | 6 | 0 |
| INC-06 | Persistent loss of service at period end | 41 | 275 | 14.9% | Unrestored | 8 | 8 |

Line counts describe each incident. An active line can appear in more than one incident, so the affected counts cannot be added to estimate unique lines. Restoration comes from the incident event. Ticket closure is measured separately from each ticket's activity.
