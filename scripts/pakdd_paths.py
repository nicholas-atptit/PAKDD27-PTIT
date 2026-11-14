"""Resolve the absolute paths the frozen pipeline expects.

The release code was written against the author's workstation and contains absolute
``K:\\VSEF NEW PAPER`` references, and config entries point at sibling release trees.
Those originals are preserved verbatim: editing them would break byte-identity with the
sealed release that every recorded hash certifies.

This module is the documented indirection layer instead. The research root resolves from,
in order:

1. ``PAKDD27_DATA_ROOT`` environment variable
2. ``data_root`` in ``pakdd_paths.json`` beside this file
3. two directories above this repository (the author's layout)

Usage in a clone::

    import sys; sys.path.insert(0, "scripts")
    from pakdd_paths import ROOT, resolve
    panel = resolve("paper_outputs/asean_event_recovery_v6_full_coverage/"
                    "FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet")

A missing file raises ``FileNotFoundError`` naming the expected absolute path and the
entitlement needed, rather than failing obscurely inside pandas.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

_HERE = Path(__file__).resolve().parent

LICENSED_HINT = (
    " This path is licence-restricted. Obtain the corresponding HOSE/IDX/SET/Bursa "
    "market-data entitlement and set PAKDD27_DATA_ROOT to your own copy. "
    "See DATA_AVAILABILITY.md for the expected SHA-256."
)


def _candidates():
    env = os.environ.get("PAKDD27_DATA_ROOT")
    if env:
        yield Path(env)
    cfg = _HERE / "pakdd_paths.json"
    if cfg.exists():
        try:
            yield Path(json.loads(cfg.read_text(encoding="utf-8"))["data_root"])
        except (KeyError, json.JSONDecodeError):
            pass
    if len(_HERE.parents) > 1:
        yield _HERE.parents[1]


ROOT = next((c for c in _candidates() if c.exists()), _HERE.parent)


# The upstream research tree keeps its releases at `paper_outputs/`; this repository
# keeps the same directories under `archive/releases/`. A data root of either shape is
# accepted, so the helper works against the original tree and against a clone.
ARCHIVE_RELEASES = "archive/releases"


def resolve(relative: str) -> Path:
    p = (ROOT / relative).expanduser()
    if not p.exists() and relative.startswith("paper_outputs/"):
        p = (ROOT / ARCHIVE_RELEASES / relative.split("/", 1)[1]).expanduser()
    if not p.exists():
        hint = LICENSED_HINT if ("parquet" in relative or "price" in relative.lower()) else ""
        raise FileNotFoundError(f"{p} does not exist.{hint}")
    return p


if __name__ == "__main__":
    print(f"PAKDD27_DATA_ROOT resolves to: {ROOT}")
    print(f"exists: {ROOT.exists()}")
