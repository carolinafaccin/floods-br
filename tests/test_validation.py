"""The pipeline must reproduce the numbers published in the paper (needs sources_dir; skipped without it)."""
import pytest

from floods import config, detoni2025

CFG = config.ROOT / "config" / "config.local.json"
pytestmark = pytest.mark.skipif(not CFG.exists(), reason="config/config.local.json not set")


def test_published_numbers():
    d = detoni2025.build(config.load())
    cmp = detoni2025.compare(d["t"], detoni2025.by_valley(d["t"]))
    assert cmp["ok"].all(), cmp[~cmp["ok"]].to_string()
