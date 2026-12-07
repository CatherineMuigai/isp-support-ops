# Frontline troubleshooting and handoff

Start with three questions. When did it start, what still works, and how many devices or lines are affected? Record the time zone and ask for the smallest repeatable check. Use the provider's approved tools and confirm scheduled maintenance or a known incident before asking anyone to interrupt their service.

| Signal | Frontline check | When and where to hand off |
| --- | --- | --- |
| One device drops Wi-Fi | Check whether a second device can browse on the same network. Compare Wi-Fi with wired access if available and permitted. | Keep the case with frontline while the issue is isolated to one device. Document which devices and connections were tested. [Microsoft Wi-Fi troubleshooting](https://support.microsoft.com/en-gb/windows/experience/connectivity-networking/fix-wi-fi-connection-issues-in-windows) |
| Multiple devices or lines lose access | Check scope, start times, connection type, and the approved incident board. If a gateway test is available, record the result and where it was run. A working gateway shows local reachability to the router. | Ask Network Operations to check for a shared incident when separate lines show the same symptom. Keep the incident status as suspected until confirmed. [Microsoft Wi-Fi troubleshooting](https://support.microsoft.com/en-gb/windows/experience/connectivity-networking/fix-wi-fi-connection-issues-in-windows) |
| Several sites fail by name | Record the exact lookup result and test an approved hostname. Compare the assigned resolver with an approved second resolver where policy allows. A one-off lookup can target a specific resolver without changing system settings. | Send reproducible differences to Network Operations with times and scope. Treat the comparison as a clue, since timeouts can also reflect reachability. [Microsoft nslookup](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/nslookup) · [Cloudflare resolver troubleshooting](https://developers.cloudflare.com/1.1.1.1/troubleshooting/) |
| Slow or intermittent transfers | Compare repeat wired measurements with Wi-Fi readings when permitted. Record device, time, and destination consistently. If a specialist asks for a path result, consider loss that persists to the destination. An intermediate router can drop probes to itself while still forwarding traffic. | Send repeatable degradation on a known-good wired connection to Network Operations with the measurement conditions. [Microsoft Wi-Fi troubleshooting](https://support.microsoft.com/en-gb/windows/experience/connectivity-networking/fix-wi-fi-connection-issues-in-windows) · [Microsoft pathping interpretation](https://learn.microsoft.com/windows-server/administration/windows-commands/pathping) |
| Test support portal returns HTTP 503 | Confirm that general browsing works. Reproduce the error in the approved test environment. Record the time, affected action, and exact status. | Send a repeatable portal-only server error to Portal Engineering with simple reproduction steps. HTTP 503 means the server is temporarily unable to handle the request. [HTTP Semantics, section 15.6.4](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.6.4) |

Keep logs to the information the receiving team needs. Leave credentials, customer identifiers, full addresses, and raw traces out of shared summaries. Review and redact diagnostic details before sharing.

## One case, two updates

In the practice report, ISP-004 is in Portal Engineering’s queue. Frontline Support still owes the customer a progress update.

**Internal handoff**

> ISP-004 · P2 · 09:45 UTC. The test support portal returned HTTP 503 from two approved connections. General browsing worked. Portal Engineering, please check the service logs around 09:45 UTC and confirm the next investigation step. Frontline Support owns the customer update due at 11:40 UTC.

**Customer-facing update**

> We reproduced the error in the test support portal and sent it to the team that manages it. We’re checking what caused it. I’ll send another update by 13:00 UTC, even if the investigation is still open.

At shift change, transfer the ticket number, current evidence, technical owner, the next technical action, and the time the customer was promised an update. Have the incoming person confirm ownership in the ticket.
