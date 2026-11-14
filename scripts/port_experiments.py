"""Port the executed robustness/ablation scripts to mount-agnostic paths.

The published experiments are the ones that were actually executed on the author's
workstation. They are not rewritten: only the absolute Windows path **string literals**
are replaced with environment-resolved expressions, and every replacement is recorded.

Method
  Every string literal in the AST whose value starts with a known Windows root is located
  by its exact source span and replaced by a `str(ROOT / "rest")` expression. This is
  token-exact: it cannot half-match a longer literal, it is independent of quoting style,
  and it fails closed if any Windows path survives.

  An earlier prefix-substring implementation left one literal unreplaced and its residual
  check missed it. The assertion at the end of `main` exists to catch that class of defect.

Run:
  python scripts/port_experiments.py --source <repo root> --out src/experiments
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import py_compile
from pathlib import Path

HEADER = '''# --------------------------------------------------------------------------- #
# Containerisation shim. Added by scripts/port_experiments.py.
# The experiment logic below is byte-identical to the executed original; only the
# absolute Windows path literals are resolved through the environment so the same
# script runs from an authorised read-only mount inside the container.
# --------------------------------------------------------------------------- #
import os as _os
from pathlib import Path as _Path

REPO = _Path(_os.environ.get("VDQ_REPOSITORY") or r"K:/VSEF NEW PAPER")
RELEASE = _Path(_os.environ.get("VDQ_RELEASE") or REPO / "paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
RWORK = _Path(_os.environ.get("VDQ_ROBUSTNESS_WORK") or r"K:/PAKDD27_ROBUSTNESS_20261113")
FINAL_WORK = _Path(_os.environ.get("VDQ_FINAL_WORK") or RWORK)
AUDIT_LEDGER = _Path(_os.environ.get("VDQ_AUDIT_LEDGER") or REPO / "PAKDD2027_AUDIT_20261112/logs/event_audit_full.csv")
RELEASE_SCRIPTS = RELEASE / "scripts"
# --------------------------------------------------------------------------- #
'''

# Longest prefix first. Matching is on the whole literal value, so order only decides
# which root wins for a nested path.
ROOTS = [
    # The audit ledger is published in this repository and ships in the image, so it is
    # resolved to the image copy rather than to a path inside the restricted bundle.
    ("K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/logs/event_audit_full.csv", "AUDIT_LEDGER"),
    ("K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z", "RELEASE"),
    ("K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112", "REPO"),
    ("K:/VSEF NEW PAPER", "REPO"),
    ("K:/PAKDD27_ROBUSTNESS_20261113", "RWORK"),
    ("K:/PAKDD27_FINAL_EXPERIMENTS_20261114", "FINAL_WORK"),
]

FILES = {
    "PAKDD27_ROBUSTNESS_20261113/READY_FOR_SUPERVISOR/scripts_and_configs/rb_core.py": "rb_core.py",
    "PAKDD27_ROBUSTNESS_20261113/scripts/00_build_context.py": "build_context.py",
    "PAKDD27_ROBUSTNESS_20261113/scripts/01_verify_baseline.py": "verify_baseline.py",
    "PAKDD27_ROBUSTNESS_20261113/scripts/02_R1_loso.py": "r1_loso.py",
    "PAKDD27_ROBUSTNESS_20261113/scripts/03_R2_boundary.py": "r2_boundary.py",
    "PAKDD27_ROBUSTNESS_20261113/scripts/04_R3_evidence.py": "r3_evidence.py",
    "PAKDD27_ROBUSTNESS_20261113/scripts/05_ablations.py": "ablations.py",
    "PAKDD27_ROBUSTNESS_20261113/scripts/06_R4_labels.py": "r4_labels.py",
    "PAKDD27_FINAL_EXPERIMENTS_20261114/ABLATIONS/scripts/run_ablations.py": "ablations_gate_table.py",
    "PAKDD27_FINAL_EXPERIMENTS_20261114/R2/reproduction_script.py": "independent_r2.py",
    "PAKDD27_FINAL_EXPERIMENTS_20261114/R3/independent_reproduction.py": "independent_r3.py",
}


def insert_point(tree: ast.Module) -> int:
    body = list(tree.body)
    i = 0
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
            and isinstance(body[0].value.value, str):
        i = 1
    while i < len(body) and isinstance(body[i], ast.ImportFrom) \
            and getattr(body[i], "module", None) == "__future__":
        i += 1
    if not i:
        return 0
    return body[i - 1].end_lineno or 0


def expression_for(value: str) -> str | None:
    norm = value.replace("\\", "/")
    for prefix, var in ROOTS:
        if norm == prefix:
            return f"str({var})"
        if norm.startswith(prefix + "/"):
            rest = norm[len(prefix) + 1:]
            return f'str({var} / "{rest}")'
    return None


def transform(text: str) -> tuple[str, list[dict]]:
    tree = ast.parse(text)
    lines = text.splitlines(keepends=True)
    hits = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            expr = expression_for(node.value)
            if expr:
                hits.append((node.lineno, node.col_offset, node.end_col_offset, node.value, expr))
    applied = []
    # Bottom-up per line so earlier column offsets stay valid.
    for lineno, c0, c1, value, expr in sorted(hits, key=lambda h: (h[0], -h[1])):
        line = lines[lineno - 1]
        lines[lineno - 1] = line[:c0] + expr + line[c1:]
        applied.append({"literal": value, "expression": expr, "line": lineno})
    body = "".join(lines)
    at = insert_point(tree)
    out_lines = body.splitlines(keepends=True)
    head, rest = "".join(out_lines[:at]), "".join(out_lines[at:])
    return head + "\n" + HEADER + rest, applied


ARCHIVE_ROOTS = ("archive/experiments", "archive/releases")


def resolve_source(src: Path, rel: str) -> Path:
    """Accept both layouts.

    The upstream research tree keeps each package at its root; this repository keeps
    the same packages under `archive/`. The porting record is about file *contents*,
    so the relative path is a lookup hint, not a claim about where the file lives.
    """
    for candidate in (src / rel, *(src / r / rel for r in ARCHIVE_ROOTS)):
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(f"{rel}: not found under {src} or its archive/ roots")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True)
    ap.add_argument("--out", default="src/experiments")
    a = ap.parse_args()
    src, out = Path(a.source), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    manifest = {"generated_by": "scripts/port_experiments.py", "method": "ast source-span replacement",
                "files": []}
    failures = []
    for rel, name in FILES.items():
        resolved = resolve_source(src, rel)
        raw = resolved.read_bytes()
        text, applied = transform(raw.decode("utf-8"))
        target = out / name
        target.write_text(text, encoding="utf-8", newline="\n")
        py_compile.compile(str(target), doraise=True, cfile=str(out / "__pycache__" / (name + "c")))

        # Fail closed: no Windows absolute path may survive outside the shim.
        body_only = text.split(HEADER, 1)[1] if HEADER in text else text
        residual = [ln.strip() for ln in body_only.splitlines()
                    if ("K:/" in ln or "K:\\" in ln or "C:/" in ln or "C:\\" in ln)]
        if residual:
            failures.append({"file": name, "residual": residual[:5]})
        manifest["files"].append({
            "published": name, "source": rel,
            "source_sha256": hashlib.sha256(raw).hexdigest(),
            "published_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
            "literals_replaced": len(applied),
            "replacements": applied,
            "residual_windows_literals": residual,
        })
        print(f"{name:26s} {len(applied):2d} literals replaced, residual={len(residual)}")

    (out / "PORT_MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    if failures:
        raise SystemExit(f"FAILED: unresolved Windows paths remain -> {failures}")
    print("\nall files ported with zero residual Windows path literals")


if __name__ == "__main__":
    main()
