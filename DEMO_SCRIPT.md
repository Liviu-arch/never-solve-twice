# Demo video script (<5 min) — Never Solve It Twice

0:00-0:30 Problem. Support teams re-solve the same ticket every week
because yesterday's fix lives in one agent's head. Theme 02: if one agent
fixed it yesterday, every agent knows it today.
0:30-1:15 Architecture. Three agents, one Meko datapack: triage searches
shared memory first, resolver records verified fixes, auditor writes the
decision trace. Show app.py agent classes briefly.
1:15-2:15 Live reuse. Ticket worded differently from the stored fix;
triage retrieves it (score shown), auditor names the exact memory reused.
No re-solving.
2:15-3:00 Knowledge base. Three runbooks uploaded to the datapack
(label printer, stock sync, failed refund); a refund question retrieves
the runbook chunk, rerank score shown.
3:00-3:45 Human correction. A wrong fix is corrected once; the next agent
gets the correction, the superseded mistake is never served again.
3:45-4:30 Metrics. Token report vs re-solve-everything baseline: reuse
rate, 0 re-solved, tokens saved as reported by Meko.
4:30-5:00 Close. What shared memory changes: fixes compound instead of
evaporating. Repo + run instructions on screen.
