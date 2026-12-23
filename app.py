#!/usr/bin/env python3
"""Never Solve It Twice — ContextCon prototype.

Three support agents share one Meko datapack:
  triage   -> searches shared memory before anyone solves from scratch
  resolver -> reuses a verified fix, or records a new one after solving
  auditor  -> writes a decision trace explaining which memory was used and why

Meko is reached through its official local CLI (meko-cli), so the demo runs
without a HackerEarth account. Swap the runner for the MCP/REST endpoint
without touching agent logic.
"""
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field

DATAPACK = os.environ.get("MEKO_DATAPACK", "never-solve-twice")
MEKO_CLI = os.environ.get("MEKO_CLI", os.path.expanduser("~/.local/bin/meko-cli"))
REUSE_THRESHOLD = float(os.environ.get("REUSE_THRESHOLD", "0.35"))


def run_meko(*args: str) -> dict:
    out = subprocess.run(
        [MEKO_CLI, *args, "--datapack", DATAPACK, "--json"],
        capture_output=True, text=True, timeout=60, check=True,
    )
    return json.loads(out.stdout)


@dataclass
class Trace:
    ticket: str
    steps: list = field(default_factory=list)

    def log(self, agent: str, action: str, detail: str) -> None:
        self.steps.append({"agent": agent, "action": action, "detail": detail})


CORRECTION_RE = re.compile(r"^CORRECTION supersedes=(\S+) ticket=(.+?) fix=(.+)$", re.S)


def superseded_ids(memories: list) -> set:
    """Ids a human correction has replaced; never serve these again."""
    out = set()
    for m in memories:
        match = CORRECTION_RE.match(m.get("memory", ""))
        if match:
            out.add(match.group(1))
    return out


class TriageAgent:
    """Searches shared memory first; never lets a known fix be re-solved."""

    def __init__(self, runner=run_meko):
        self.runner = runner

    def check(self, ticket: str, trace: Trace) -> dict | None:
        result = self.runner("search", ticket)
        memories = result.get("results", {}).get("memory", [])
        savings = result.get("token_savings", {})
        trace.log("triage", "search_shared_memory",
                  f"{len(memories)} candidate(s); tokens_saved={savings.get('tokens_saved')}")
        dead = superseded_ids(memories)
        live = [m for m in memories if m.get("id") not in dead]
        if dead:
            trace.log("triage", "skip_superseded_fix",
                      f"corrected memory {sorted(dead)} not served again")
        live.sort(key=lambda m: m.get("score", 0), reverse=True)
        if live and live[0].get("score", 0) >= REUSE_THRESHOLD:
            best = live[0]
            trace.log("triage", "reuse_verified_fix",
                      f"memory {best['id']} score={best['score']:.3f}")
            return best
        trace.log("triage", "no_reusable_fix", "escalate to resolver")
        return None


class ResolverAgent:
    def __init__(self, runner=run_meko):
        self.runner = runner

    def record_fix(self, ticket: str, fix: str, trace: Trace) -> dict:
        text = f"Support fix verified: ticket={ticket!r} fix={fix!r}"
        result = self.runner("add_memory", text)
        trace.log("resolver", "record_fix_in_shared_memory", text)
        return result

    def correct_fix(self, ticket: str, wrong_memory_id: str,
                    corrected_fix: str, trace: Trace) -> dict:
        """Human correction, recorded once: later agents retrieve the
        correction, and triage never serves the superseded fix again."""
        text = (f"CORRECTION supersedes={wrong_memory_id} "
                f"ticket={ticket} fix={corrected_fix}")
        result = self.runner("add_memory", text)
        trace.log("resolver", "record_human_correction", text)
        return result


class AuditorAgent:
    """Decision trace: why this answer, from which shared memory."""

    def explain(self, trace: Trace, reused: dict | None) -> str:
        if reused:
            return (f"Reused shared memory {reused['id']} "
                    f"(score {reused['score']:.3f}) instead of solving from scratch. "
                    f"Steps: " + " -> ".join(f"{s['agent']}:{s['action']}" for s in trace.steps))
        return ("No reusable memory above threshold; resolver must solve and record. "
                "Steps: " + " -> ".join(f"{s['agent']}:{s['action']}" for s in trace.steps))


def handle_ticket(ticket: str, new_fix: str | None = None, runner=run_meko) -> dict:
    trace = Trace(ticket=ticket)
    reused = TriageAgent(runner).check(ticket, trace)
    if reused is None and new_fix:
        ResolverAgent(runner).record_fix(ticket, new_fix, trace)
    return {
        "ticket": ticket,
        "reused_memory": reused["memory"] if reused else None,
        "decision_trace": AuditorAgent().explain(trace, reused),
        "steps": trace.steps,
    }


def handle_correction(ticket: str, wrong_memory_id: str,
                      corrected_fix: str, runner=run_meko) -> dict:
    trace = Trace(ticket=ticket)
    ResolverAgent(runner).correct_fix(ticket, wrong_memory_id,
                                      corrected_fix, trace)
    return {"ticket": ticket, "superseded_memory": wrong_memory_id,
            "corrected_fix": corrected_fix, "steps": trace.steps}


def token_report(tickets: list, runner=run_meko) -> dict:
    """Same tickets, with shared memory: how often a fix was reused
    instead of re-solved, and what Meko reports saving per search.
    The no-Meko baseline re-solves every ticket from scratch, so its
    reuse count is zero by construction."""
    reused, saved = 0, 0
    for ticket in tickets:
        trace = Trace(ticket=ticket)
        result = runner("search", ticket)
        saved += result.get("token_savings", {}).get("tokens_saved", 0) or 0
        memories = result.get("results", {}).get("memory", [])
        dead = superseded_ids(memories)
        live = [m for m in memories if m.get("id") not in dead]
        if live and max(m.get("score", 0) for m in live) >= REUSE_THRESHOLD:
            reused += 1
    total = len(tickets)
    return {"tickets": total, "reused": reused,
            "re_solved": total - reused,
            "reuse_rate": round(reused / total, 3) if total else 0.0,
            "tokens_saved_reported_by_meko": saved,
            "baseline_without_meko": {"reused": 0, "re_solved": total}}


if __name__ == "__main__":
    ticket = " ".join(sys.argv[1:]) or "label kurir tidak tercetak, apa solusinya?"
    print(json.dumps(handle_ticket(ticket), indent=2, ensure_ascii=False))
