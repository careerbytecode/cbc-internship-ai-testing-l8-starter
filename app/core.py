"""The core of the flaky test triage app: the rules of your Level 2 CI work in plain Python. A test that fails and then
passes again on its own is flaky; a test that keeps failing from one commit on is broken. No web code here."""
import qa2_data as DD

from app.my_set import SET   # Day 1 writes app/my_set.py with your set number;      # your set number: the shop whose CI runs sample() uses
TITLE = "Flaky or broken?"
BROKEN_RUN = 3     # this many failures in a row at the end = broken
FIELDS = {"test": {"type": "choice", "choices": DD.SUITE}, "history": {"type": "str", "max_len": 80}}


def predict(x):
    """x = test + history (P = pass, F = fail, oldest first). Returns label, score (0-100) and the why."""
    h = "".join(c for c in x["history"].upper() if c in "PF")
    if len(h) < 3:
        return {"label": "watch", "score": 20, "why": ["need at least 3 runs (P and F only)"]}
    fails = h.count("F"); tail = len(h) - len(h.rstrip("F"))
    if tail >= BROKEN_RUN:
        return {"label": "broken", "score": 100, "why": [f"{tail} failures in a row since run {len(h) - tail + 1}", "fix now: find the commit where it started"]}
    if "FP" in h:
        return {"label": "flaky", "score": 60, "why": [f"failed {fails} of {len(h)} runs and passed again without a fix", "quarantine it and open a ticket"]}
    if fails:
        return {"label": "watch", "score": 30, "why": [f"failed only the last {tail} run(s): rerun once"]}
    return {"label": "healthy", "score": 0, "why": [f"passed all {len(h)} runs"]}


def history(s, test, upto=40):
    return "".join("P" if r["results"][test] == "pass" else "F" for r in DD.ci_runs(s)[:upto])


def sample(s, k):
    """A real test of set s with its history up to one of the 40 CI runs."""
    t = DD.SUITE[k % len(DD.SUITE)]
    return {"test": t, "history": history(s, t, 20 + (7 * k) % 21)}


CASES = [   # 8 histories a senior tester checked
    ({"test": "test_login", "history": "PPPPPPPPPP"}, "healthy"),
    ({"test": "test_search", "history": "PPPPPPPPPPPPPPPPPPPP"}, "healthy"),
    ({"test": "test_coupon", "history": "PPFPPPPFPPPP"}, "flaky"),
    ({"test": "test_cart_total", "history": "PFPPPPPPFPPP"}, "flaky"),
    ({"test": "test_checkout", "history": "PPPPPPPPFFFF"}, "broken"),
    ({"test": "test_payment_page", "history": "PPPPPPPFFFFFFFFF"}, "broken"),
    ({"test": "test_login", "history": "PPPPPPPPPF"}, "watch"),
    ({"test": "test_search", "history": "PF"}, "watch"),
]
