"""Compare regenerated artefacts with the published ones by scientific content.

Byte identity is not the right criterion across directories: provenance columns record
absolute paths, and figure binaries embed a producer string. This script separates the two
questions:

  1. STRUCTURAL  — same rows, same columns, same sort order?
  2. CONTENT     — after normalising path-like values, are all cells equal?

It is used to explain every artefact whose SHA-256 differs, so a byte difference is never
waved away as "expected" without evidence.

Run:
  python scripts/diff_published_vs_reproduced.py \
      --published local-data/release \
      --reproduced local-work/release \
      --out reproducibility/runs/artefact_content_diff.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

import pandas as pd

# Values that legitimately differ across directories or runs.
PATHY = re.compile(r"(^[A-Za-z]:[\\/])|(/research/)|(^/app/)|([A-Za-z]:\\\\VSEF)|([A-Za-z]:\\\\PAKDD)")
TS = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d")
VERSIONISH = re.compile(r"(Pillow|matplotlib version|CreationDate|Producer)")


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load(p: Path):
    if p.suffix == ".csv":
        return pd.read_csv(p, dtype=str, keep_default_na=False, low_memory=False)
    if p.suffix == ".parquet":
        return pd.read_parquet(p)
    return None


def cell_is_pathy(v) -> bool:
    s = str(v)
    return bool(PATHY.search(s)) or bool(TS.match(s))


def _norm(v) -> str:
    """Normalise the two documented cross-platform byte differences."""
    return str(v).replace("\r\n", "\n").replace("\\", "/")


HASHY = re.compile(r"(sha256|_bytes$|^bytes$|data_sha|^size$)", re.I)


def compare_frames(a: pd.DataFrame, b: pd.DataFrame) -> dict:
    out = {"published_rows": len(a), "reproduced_rows": len(b),
           "published_cols": len(a.columns), "reproduced_cols": len(b.columns)}
    out["same_shape"] = len(a) == len(b) and list(a.columns) == list(b.columns)
    if not out["same_shape"]:
        out["only_published_cols"] = sorted(set(a.columns) - set(b.columns))
        out["only_reproduced_cols"] = sorted(set(b.columns) - set(a.columns))
        return out
    differing = []
    for c in a.columns:
        x, y = a[c].astype(str), b[c].astype(str)
        eq = (x == y) | (x.isna() & y.isna())
        if eq.all():
            continue
        mask = ~eq
        n = int(mask.sum())
        xs, ys = x[mask], y[mask]
        if bool((xs.map(_norm) == ys.map(_norm)).all()):
            # Only the platform separator or line ending differs: same recorded value.
            cls = "PATH_SEPARATOR_ONLY"
        elif bool(xs.map(cell_is_pathy).all() and ys.map(cell_is_pathy).all()):
            cls = "PROVENANCE_PATH_OR_TIMESTAMP"
        elif HASHY.search(c):
            cls = "HASH_OR_SIZE_OF_BYTE_DIFFERENT_ARTEFACT"
        else:
            cls = "SCIENTIFIC_CONTENT"
        differing.append({"column": c, "n_differing": n,
                          "published_example": str(xs.iloc[0])[:160],
                          "reproduced_example": str(ys.iloc[0])[:160],
                          "classification": cls})
    out["differing_columns"] = differing
    out["scientific_differences"] = [d for d in differing if d["classification"] == "SCIENTIFIC_CONTENT"]
    if not differing:
        verdict = "IDENTICAL_CONTENT"
    elif out["scientific_differences"]:
        verdict = "SCIENTIFIC_DIFFERENCE"
    elif all(d["classification"] == "PATH_SEPARATOR_ONLY" for d in differing):
        verdict = "IDENTICAL_CONTENT"
    else:
        verdict = "PROVENANCE_ONLY"
    out["verdict"] = verdict
    return out


def compare_json(a: dict, b: dict) -> dict:
    def walk(x, y, path=""):
        diffs = []
        if type(x) is not type(y) and not (isinstance(x, (int, float)) and isinstance(y, (int, float))):
            return [{"path": path, "published": str(x)[:120], "reproduced": str(y)[:120]}]
        if isinstance(x, dict):
            for k in sorted(set(x) | set(y)):
                if k not in x or k not in y:
                    diffs.append({"path": f"{path}.{k}", "published": str(x.get(k))[:120],
                                  "reproduced": str(y.get(k))[:120]})
                else:
                    diffs += walk(x[k], y[k], f"{path}.{k}")
        elif isinstance(x, list):
            if len(x) != len(y):
                diffs.append({"path": f"{path}.len", "published": len(x), "reproduced": len(y)})
            for i, (p, q) in enumerate(zip(x, y)):
                diffs += walk(p, q, f"{path}[{i}]")
        else:
            if isinstance(x, float) and isinstance(y, float):
                if abs(x - y) > 1e-15:
                    diffs.append({"path": path, "published": x, "reproduced": y})
            elif x != y:
                diffs.append({"path": path, "published": str(x)[:120], "reproduced": str(y)[:120]})
        return diffs

    d = walk(a, b)
    sci = [x for x in d if not cell_is_pathy(x.get("published")) and not cell_is_pathy(x.get("reproduced"))]
    return {"n_differences": len(d), "differences": d[:40], "scientific_differences": sci,
            "verdict": "IDENTICAL_CONTENT" if not d else
                       ("PROVENANCE_ONLY" if not sci else "SCIENTIFIC_DIFFERENCE")}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--published", required=True)
    ap.add_argument("--reproduced", required=True)
    ap.add_argument("--manifest", default="reproducibility/expected_results.json")
    ap.add_argument("--out", default="reproducibility/runs/artefact_content_diff.json")
    a = ap.parse_args()
    pub, rep = Path(a.published), Path(a.reproduced)
    expected = json.loads(Path(a.manifest).read_text(encoding="utf-8"))

    results = []
    for rel in sorted(expected.get("artifacts") or {}):
        rel_n = rel.replace("\\", "/")
        p, q = pub / rel_n, rep / rel_n
        rec = {"path": rel_n, "published_present": p.is_file(), "reproduced_present": q.is_file()}
        if not (p.is_file() and q.is_file()):
            rec["verdict"] = "MISSING"
            rec["sha256_published"] = sha(p) if p.is_file() else None
            rec["sha256_reproduced"] = sha(q) if q.is_file() else None
            results.append(rec)
            continue
        rec["sha256_published"] = sha(p)
        rec["sha256_reproduced"] = sha(q)
        rec["byte_identical"] = rec["sha256_published"] == rec["sha256_reproduced"]
        if rec["byte_identical"]:
            rec["verdict"] = "BYTE_IDENTICAL"
            results.append(rec)
            continue
        if p.suffix in (".csv", ".parquet"):
            try:
                rec.update(compare_frames(load(p), load(q)))
            except Exception as exc:
                rec["verdict"] = f"COMPARISON_ERROR: {exc!r}"
        elif p.suffix == ".json":
            try:
                rec.update(compare_json(json.loads(p.read_text()), json.loads(q.read_text())))
            except Exception as exc:
                rec["verdict"] = f"COMPARISON_ERROR: {exc!r}"
        else:
            rec["verdict"] = "BINARY_NO_CONTENT_MODEL"
        results.append(rec)

    tally: dict[str, int] = {}
    for r in results:
        tally[r["verdict"]] = tally.get(r["verdict"], 0) + 1

    payload = {"published": str(pub), "reproduced": str(rep), "n_artefacts": len(results),
               "tally": tally, "artefacts": results}
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False, default=str), encoding="utf-8")

    print(f"artefacts compared : {len(results)}")
    for k, v in sorted(tally.items()):
        print(f"  {k:32s} {v}")
    print()
    for r in results:
        if r["verdict"] in ("SCIENTIFIC_DIFFERENCE",) or r["verdict"].startswith("COMPARISON_ERROR"):
            print(f"!! {r['path']} -> {r['verdict']}")
            for d in (r.get("scientific_differences") or [])[:6]:
                print("    ", d)


if __name__ == "__main__":
    main()
