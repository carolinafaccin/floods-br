"""Helpers of the case figures."""
from floods import figures


def test_pct_marks_small_shares():
    assert figures._pct(0) == "0%"
    assert figures._pct(0.03) == "<1%"
    assert figures._pct(42.4) == "42%"


def test_label_offsets():
    assert figures._label("Canoas") == ("Canoas", 0, 0)
    assert figures._label(("Porto Alegre", 10, -12)) == ("Porto Alegre", 10, -12)
