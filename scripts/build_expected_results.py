"""Write reproducibility/expected_results.json from the published research artefacts.

Thin wrapper around `pakdd27.expected.build_payload` so the verifier and the builder
cannot drift apart: both call the same extraction.

Run once on the author's workstation, then commit the output.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pakdd27.expected import build_payload  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--release", required=True, help="Published release workspace")
    ap.add_argument("--repo", default=".", help="Publication repository root (robustness artefacts)")
    ap.add_argument("--out", default="reproducibility/expected_results.json")
    a = ap.parse_args()
    payload = build_payload(Path(a.release), Path(a.repo))
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"experiments: {len(payload['experiments'])}")
    print(f"artifacts  : {len(payload['artifacts'])}")
    print(f"written    : {out}")


if __name__ == "__main__":
    main()
