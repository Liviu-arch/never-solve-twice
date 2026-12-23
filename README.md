# Never Solve It Twice

ContextCon (Yugabyte / HackerEarth) entry prototype, theme 02 Agentic support:
"If one agent fixed it yesterday, every agent knows it today."

Three support agents share one Meko datapack:

- **Triage** searches shared memory before anyone solves from scratch, and
  reuses a verified fix when relevance clears the threshold.
- **Resolver** records every newly verified fix back into the same datapack,
  so the next agent inherits it.
- **Auditor** emits a decision trace naming the exact memory reused and its
  relevance score, answering "why did the agent do that?".

## Verified locally, 19 December 2026

- Meko 1.20261215.0 installed from the official installer (checksum verified),
  running locally on Linux, no HackerEarth account needed to build.
- Datapack `never-solve-twice` created; one verified support fix stored.
- A differently worded ticket retrieved that fix from shared memory
  (score 0.483).
- Prototype in `app.py` wraps the official `meko-cli`; unit tests cover
  reuse, record-on-miss, and low-score rejection.
- Human-correction flow added 19 December 2026: a wrong fix is corrected
  once (`CORRECTION supersedes=<id> ...`), triage then serves the
  correction and never the superseded mistake. Unit-tested (6/6).
- Token/context metrics added: `token_report` runs the same tickets with
  shared memory vs the re-solve-everything baseline. Locked live rerun
  23 December 2026: 2/2 tickets reused, 0 re-solved, Meko reporting
  1,800 tokens saved per search, 3,600 total for the two searches;
  server stopped again after the run. (An earlier 19 December run
  reported a different per-search figure; use the 23 December number.)
- Knowledge base added 19 December 2026 (evening): three support runbooks
  in `runbooks/` (label printer, stock sync, failed refund) uploaded to
  the datapack, all indexed COMPLETED; a differently worded refund
  question retrieved the refund runbook chunk (rerank score 0.942).
  Demo video script (<5 min) drafted in `DEMO_SCRIPT.md`. Tests still
  pass; server stopped again after verification.

## Run

```sh
~/.local/bin/meko start
python3 app.py "label kurir tidak tercetak, apa solusinya?"
python3 -c "import sys; sys.path.insert(0,'tests'); sys.path.insert(0,'.'); import test_app; [getattr(test_app,n)() for n in dir(test_app) if n.startswith('test_')]"
```

## Still to do before submission (deadline 17 Jan 2027 23:59 PT)

1. HackerEarth registration (parked; build does not wait on it).
2. Public GitHub repo (package checked 20 December 2026, no credentials
   in source; checklist in `SUBMISSION.md`), demo video under 5 minutes
   (script ready in `DEMO_SCRIPT.md`).
3. Internal target: submit before 15 Jan 2027 so Literacy phase 1
   (closes 20 Jan 2027 06:59 WIB) keeps the final days.
