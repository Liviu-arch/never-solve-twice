import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app import handle_ticket


def fake_runner_factory(memories):
    calls = []
    def runner(*args):
        calls.append(args)
        if args[0] == "search":
            return {"results": {"memory": memories},
                    "token_savings": {"tokens_saved": 9800}}
        return {"results": [{"id": "new-1", "event": "ADD"}]}
    return runner, calls


def test_reuses_verified_fix():
    runner, calls = fake_runner_factory(
        [{"id": "m1", "memory": "kosongkan antrean cetak", "score": 0.48}])
    out = handle_ticket("label tidak tercetak", runner=runner)
    assert out["reused_memory"] == "kosongkan antrean cetak"
    assert "m1" in out["decision_trace"]
    assert [c[0] for c in calls] == ["search"]  # solved zero times again


def test_records_new_fix_when_memory_misses():
    runner, calls = fake_runner_factory([])
    out = handle_ticket("error baru", new_fix="restart layanan", runner=runner)
    assert out["reused_memory"] is None
    assert [c[0] for c in calls] == ["search", "add_memory"]


def test_low_score_not_reused():
    runner, _ = fake_runner_factory(
        [{"id": "m2", "memory": "tidak relevan", "score": 0.10}])
    out = handle_ticket("tiket lain", runner=runner)
    assert out["reused_memory"] is None


def test_correction_supersedes_wrong_fix():
    from app import handle_correction
    runner, calls = fake_runner_factory([])
    out = handle_correction("label tidak tercetak", "m1",
                            "ganti kabel USB, bukan kosongkan antrean",
                            runner=runner)
    assert out["superseded_memory"] == "m1"
    assert calls[0][0] == "add_memory"
    assert calls[0][1].startswith("CORRECTION supersedes=m1 ")


def test_triage_serves_correction_not_mistake():
    runner, _ = fake_runner_factory([
        {"id": "m1", "memory": "kosongkan antrean cetak", "score": 0.60},
        {"id": "m9", "score": 0.55,
         "memory": "CORRECTION supersedes=m1 ticket=label tidak tercetak "
                   "fix=ganti kabel USB"},
    ])
    out = handle_ticket("label tidak tercetak lagi", runner=runner)
    assert "ganti kabel USB" in out["reused_memory"]
    assert "kosongkan antrean" not in out["reused_memory"]
    assert any(s["action"] == "skip_superseded_fix" for s in out["steps"])


def test_token_report_counts_reuse_vs_baseline():
    from app import token_report
    runner, _ = fake_runner_factory(
        [{"id": "m1", "memory": "kosongkan antrean cetak", "score": 0.48}])
    out = token_report(["tiket a", "tiket b"], runner=runner)
    assert out["reused"] == 2 and out["re_solved"] == 0
    assert out["tokens_saved_reported_by_meko"] == 19600
    assert out["baseline_without_meko"] == {"reused": 0, "re_solved": 2}
