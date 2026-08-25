"""
The blocking-gap override is a safeguard, and safeguards need to be tested
at the boundary they protect — not only observed when they happen to fire.

With the full 23-document corpus the demonstration system scores low enough
that the numeric band is already `not_ready`, so the override does not change
the verdict in the live assessment. That is the correct outcome, but it means
nothing in the running app exercises the override path. These tests do,
directly: they construct the exact situation the override exists for (a
score that alone would band as ready/conditional while blocking gaps are
open) and assert the verdict is forced down, with the reason recorded rather
than the score silently rewritten.
"""
from app.assessment_engine import apply_blocking_override


def _matrix(band, score=0.72):
    return {"band": band, "overall_score": score}


def _gaps(blocking):
    return {"by_severity_counts": {"blocking": blocking, "high": 3, "medium": 5, "low": 2}}


def test_override_forces_not_ready_when_blocking_gaps_are_open():
    m = apply_blocking_override(_matrix("conditional"), _gaps(4))
    assert m["band"] == "not_ready"
    assert m["band_before_override"] == "conditional"
    assert m["blocking_gap_count"] == 4
    assert "blocking gap" in m["band_override_reason"]


def test_override_applies_to_a_ready_band_too():
    """A high score must not be able to outvote an open blocking gap."""
    m = apply_blocking_override(_matrix("ready", score=0.91), _gaps(1))
    assert m["band"] == "not_ready"
    assert m["band_before_override"] == "ready"


def test_override_leaves_the_numeric_score_untouched():
    """The override changes the verdict, never the measurement — otherwise the
    score would silently disagree with the evidence behind it."""
    m = apply_blocking_override(_matrix("conditional", score=0.556), _gaps(2))
    assert m["overall_score"] == 0.556


def test_no_override_when_no_blocking_gaps():
    m = apply_blocking_override(_matrix("conditional"), _gaps(0))
    assert m["band"] == "conditional"
    assert m["band_override_reason"] is None
    assert m["blocking_gap_count"] == 0


def test_already_not_ready_records_count_without_claiming_an_override():
    """The live case: the score alone already bands not_ready. The blocking
    count must still be reported, but no override should be claimed."""
    m = apply_blocking_override(_matrix("not_ready", score=0.339), _gaps(9))
    assert m["band"] == "not_ready"
    assert m["blocking_gap_count"] == 9
    assert m["band_override_reason"] is None
    assert "band_before_override" not in m
