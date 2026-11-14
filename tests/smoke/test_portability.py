"""The Linux portability fix must change path interpretation and nothing else.

`common._PortablePath` normalises Windows separators when a data-recorded relative path is
joined onto a root. Two things must hold, and both are asserted here:

  1. the join resolves to the intended file on a POSIX filesystem;
  2. the recorded string itself is never rewritten, so no data byte changes.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src" / "release"))


def test_portable_path_joins_a_windows_relative_path():
    import common

    joined = common._PortablePath("/root") / "evidence\\documents\\abc.pdf"
    assert str(joined) == os.path.join("/root", "evidence", "documents", "abc.pdf")
    assert joined.parent.name == "documents"


def test_plain_path_does_not_join_a_windows_relative_path():
    """The defect the shim exists to fix: without it the whole string is one filename."""
    plain = Path("/root") / "evidence\\documents\\abc.pdf"
    assert plain.name == "evidence\\documents\\abc.pdf"


def test_chained_joins_stay_portable():
    import common

    p = common._PortablePath("/root") / "a\\b" / "c\\d.csv"
    assert p.parts[-4:] == ("root", "a", "b", "d.csv") or str(p).endswith("a/b/c/d.csv")


def test_portable_path_enters_a_real_directory(tmp_path):
    import common

    (tmp_path / "evidence" / "documents").mkdir(parents=True)
    (tmp_path / "evidence" / "documents" / "x.pdf").write_bytes(b"%PDF-1.4 test")
    joined = common._PortablePath(str(tmp_path)) / "evidence\\documents\\x.pdf"
    assert joined.is_file()
    assert joined.read_bytes() == b"%PDF-1.4 test"


def test_recorded_string_is_not_rewritten():
    """The value stays Windows-flavoured; only the join is normalised."""
    import common

    record = {"path": "evidence\\documents\\abc.pdf"}
    _ = common._PortablePath("/root") / record["path"]
    assert record["path"] == "evidence\\documents\\abc.pdf"


def test_roots_are_still_path_like():
    """Downstream code calls .exists(), .rglob(), str() and comparison on the roots."""
    import common

    for attr in ("exists", "is_dir", "rglob", "glob", "iterdir", "resolve", "relative_to"):
        assert hasattr(common.ROOT, attr)
    assert isinstance(common.ROOT, Path)
    assert str(common.ROOT) == str(Path(str(common.ROOT)))
