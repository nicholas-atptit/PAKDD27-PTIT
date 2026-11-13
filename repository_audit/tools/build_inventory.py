"""Read-only repository inventory for the VSEF NEW PAPER workspace.

Walks the project root, records one row per file (size, mtime, extension, git-tracked flag,
rule-based category, SHA-256) and writes ONLY into the repository_audit/ directory.
It never opens a file for writing outside that directory, never moves, renames or deletes.

Usage:  python -I repository_audit/tools/build_inventory.py [PROJECT_ROOT]

Skipped (listed in INVENTORY_SUMMARY.json, not enumerated): the root .git, root .venv, any
nested .git directory, and the repository_audit/ output directory itself.

Category vocabulary follows the task brief: CANONICAL, SOURCE, CODE, CONFIG, EXPERIMENT,
RESULT, MANUSCRIPT, ARCHIVE, DUPLICATE, TEMPORARY, UNKNOWN. Categories come from path/extension
rules plus documentary evidence (git-tracked on the tagged release branch). A rule NEVER
declares a file disposable on its name alone: TEMPORARY rows still carry a `note`.
Byte-identical files are reported through dup_group/dup_count, not re-categorised, because
copies with different provenance or role must be preserved.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import PurePosixPath

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.getcwd())
OUT = os.path.join(ROOT, "repository_audit")
SKIP_ROOT_DIRS = {".git", ".venv", "repository_audit"}
CODE_EXT = {".py", ".sh", ".ps1", ".bat", ".ipynb", ".r", ".sql", ".js", ".ts", ".cmd"}
CONFIG_EXT = {".yaml", ".yml", ".toml", ".ini", ".cfg", ".env", ".lock"}
DOC_EXT = {".docx", ".doc", ".pdf", ".tex", ".bib", ".odt", ".pptx"}
DATA_EXT = {".csv", ".tsv", ".parquet", ".json", ".jsonl", ".xlsx", ".xls", ".feather", ".pkl", ".zip", ".npz", ".npy", ".h5"}

# Phase-2 correction (2026-11-13): the earlier rule marked P2_JOURNAL_REVISION_20261109/FINAL_SUBMISSION_JOURNAL_OF_FORECASTING/
# CANONICAL on the strength of a session-memory note ("released 2026-11-11"). No repository file says "released"; the package's own
# QA report says nothing was submitted and the verdict is conditional. No package is classified CANONICAL on recency or memory.
CANONICAL_PREFIXES: tuple = ()
CODE_TOPS = {"src", "shared", "scripts", "tests", "apps", "eodhd_asean_downloader", "financial_ml_transferability"}
SOURCE_TOPS = {"external"}
SOURCE_DATA_SUBDIRS = {"raw", "ohlcv", "quality", "manifests", "event_recovery"}
DERIVED_DATA_SUBDIRS = {"lakehouse", "processed", "exports", "spark_warehouse"}
CONFIG_TOPS = {"config", "configs"}
ARCHIVE_TOPS = {"_DELETE_BLOCKED_BY_ACL", "_RECOVERY", "_REPO_CURATION"}


VENDORED_TOOL_PREFIXES = ("P2_P3_P4_FINAL_PRE_SUBMISSION_REPAIR_2026/tools/LibreOffice/",)
VENDORED_SEGMENTS = {"site-packages", "_deps", "LibreOffice", "LibreOfficeExtract", "sheet_reader_env"}
ENV_ROOTS: tuple[str, ...] = ()  # filled in main(): directories that contain a pyvenv.cfg


def classify(rel: str, tracked: bool) -> tuple[str, str, str]:
    """Return (category, rule, note) for a POSIX-style relative path."""
    p = PurePosixPath(rel)
    parts = p.parts
    top = parts[0]
    ext = p.suffix.lower()
    if top in {".serena", ".agents", ".codex", ".vscode"}:
        return "CONFIG", "tool-state", "editor/agent tool state"
    if not tracked and (
        rel.startswith(ENV_ROOTS)
        or rel.startswith(VENDORED_TOOL_PREFIXES)
        or any(s in VENDORED_SEGMENTS or s.endswith(".dist-info") for s in parts)
    ):
        return "TEMPORARY", "vendored-environment", (
            "vendored virtualenv / bundled tool; regenerable only if a lockfile exists - it may be the only "
            "record of the exact versions used, so review before any removal"
        )
    if "__pycache__" in parts or ext in {".pyc", ".pyo"}:
        return "TEMPORARY", "pycache", "Python bytecode cache; regenerable"
    if top.startswith(".pytest_tmp_") or top == "audit_tmp_basetemp" or top == ".pytest_cache":
        return "TEMPORARY", "pytest-basetemp", (
            "gitignored pytest base temp; path is CITED by frozen evidence records - do not delete or move"
        )
    if rel.startswith(CANONICAL_PREFIXES):
        return "CANONICAL", "memory-released-package", "released P2 submission package per 2026-11-11 record"
    if len(parts) == 1:
        if tracked:
            return "CANONICAL", "git-tracked-root", "tracked on the tagged release branch"
        if p.name in {"README.md", "AGENTS.md", "pyproject.toml", "requirements.txt", "uv.lock", ".gitignore", ".gitattributes"}:
            return "CONFIG" if p.name != "README.md" and p.name != "AGENTS.md" else "CANONICAL", "root-project-file", ""
        if ext in CODE_EXT:
            return "CODE", "root-script", "loose root script"
        if ext in DOC_EXT:
            return "MANUSCRIPT", "root-document", "loose root document; referenced by frozen evidence"
        return "UNKNOWN", "root-loose-file", "loose root file; role undetermined"
    if tracked:
        return "CANONICAL", "git-tracked", "tracked on the tagged release branch (pit-five-market-v8.1.1-final)"
    if top in ARCHIVE_TOPS:
        return "ARCHIVE", "quarantine-or-recovery", "recovery / quarantine / curation workspace"
    if top == "data":
        sub = parts[1] if len(parts) > 2 else ""
        if sub in SOURCE_DATA_SUBDIRS:
            return "SOURCE", "data-source", "shared immutable dataset or its metadata"
        if sub in DERIVED_DATA_SUBDIRS:
            return "EXPERIMENT", "data-derived", "derived data product"
        return "UNKNOWN", "data-other", ""
    if top in SOURCE_TOPS:
        return "SOURCE", "external-snapshot", "third-party source snapshot kept verbatim"
    if top in CONFIG_TOPS:
        return "CONFIG", "config-dir", ""
    if top == "docs":
        return "CANONICAL" if ext in {".md", ".csv"} else "UNKNOWN", "docs-dir", "refactor records / protocols"
    if top == "papers":
        if ext in CODE_EXT:
            return "CODE", "paper-module-code", ""
        if ext in CONFIG_EXT or "config" in parts:
            return "CONFIG", "paper-module-config", ""
        if "manuscript" in parts or ext in DOC_EXT:
            return "MANUSCRIPT", "paper-module-manuscript", ""
        if "outputs" in parts or "supplementary" in parts:
            return "EXPERIMENT", "paper-module-outputs", "validation status not asserted"
        return "EXPERIMENT", "paper-module-other", ""
    if top in CODE_TOPS:
        if ext in CODE_EXT:
            return "CODE", "code-top", ""
        if ext in CONFIG_EXT or p.name in {"pyproject.toml", "requirements.txt"}:
            return "CONFIG", "code-top-config", ""
        if ext in DOC_EXT or ext == ".md":
            return "MANUSCRIPT" if ext in DOC_EXT else "CANONICAL", "code-top-doc", "documentation inside a code tree"
        return "EXPERIMENT", "code-top-output", "outputs/fixtures inside a code tree"
    # Dated release / audit / revision packages and research workspaces:
    # authority of the package is undetermined, so only the file's own type is classified.
    if ext in CODE_EXT:
        return "CODE", "package-code", "authority of enclosing package undetermined"
    if ext in DOC_EXT:
        return "MANUSCRIPT", "package-manuscript", "authority of enclosing package undetermined"
    if ext in CONFIG_EXT:
        return "CONFIG", "package-config", ""
    if ext in DATA_EXT or ext in {".md", ".txt", ".log", ".html", ".png", ".svg", ".jpg"}:
        return "EXPERIMENT", "package-evidence", "intermediate/evidence output; validation not asserted"
    return "UNKNOWN", "package-other", "no rule matched"


def sha256_of(path: str) -> tuple[str, str]:
    try:
        h = hashlib.sha256()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest(), "ok"
    except OSError as exc:  # ACL-blocked, locked, vanished: record, never abort
        return "", f"error:{type(exc).__name__}:{exc.errno}"


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    tracked = set(
        subprocess.run(["git", "-C", ROOT, "ls-files", "-z"], capture_output=True, text=True, encoding="utf-8").stdout.split("\0")
    )
    tracked.discard("")

    # Reuse hashes from a previous run when path, size and mtime are unchanged (incremental re-run).
    # The previous file is moved - never overwritten or deleted - into repository_audit/_superseded/.
    prev_inv = os.path.join(OUT, "INVENTORY.csv")
    cache: dict[str, tuple[str, str, str]] = {}
    if os.path.exists(prev_inv):
        with open(prev_inv, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r.get("sha256"):
                    cache[r["path"]] = (r["size"], r["mtime_utc"], r["sha256"])
        stamp = datetime.fromtimestamp(os.path.getmtime(prev_inv), timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        os.makedirs(os.path.join(OUT, "_superseded"), exist_ok=True)
        for name in ("INVENTORY.csv", "DUPLICATE_GROUPS.csv", "INVENTORY_SUMMARY.json"):
            src = os.path.join(OUT, name)
            dst = os.path.join(OUT, "_superseded", f"{os.path.splitext(name)[0]}_{stamp}{os.path.splitext(name)[1]}")
            if os.path.exists(src) and not os.path.exists(dst):
                os.rename(src, dst)

    rows: list[dict] = []
    nested_repos: list[str] = []
    junction_aliases: list[dict] = []
    skipped: dict[str, int] = defaultdict(int)
    lower_seen: dict[str, str] = {}
    case_collisions: list[tuple[str, str]] = []

    for dirpath, dirnames, filenames in os.walk(ROOT, followlinks=False):
        rel_dir = os.path.relpath(dirpath, ROOT).replace(os.sep, "/")
        if rel_dir == ".":
            dirnames[:] = [d for d in dirnames if d not in SKIP_ROOT_DIRS]
        kept = []
        for d in dirnames:
            if d == ".git":
                nested_repos.append((rel_dir + "/" + d) if rel_dir != "." else d)
                continue
            dfull = os.path.join(dirpath, d)
            # NTFS junctions / directory symlinks are ALIASES of other trees. Descending into them counts the same
            # bytes twice (and a link-following delete would reach live data). Record, do not descend.
            if os.path.isjunction(dfull) or os.path.islink(dfull):
                try:
                    tgt = os.readlink(dfull)
                except OSError:
                    tgt = "?"
                alias_rel = (rel_dir + "/" + d) if rel_dir != "." else d
                junction_aliases.append({"path": alias_rel, "target": tgt})
                continue
            kept.append(d)
        dirnames[:] = kept
        for f in filenames:
            rel = f if rel_dir == "." else f"{rel_dir}/{f}"
            low = rel.lower()
            if low in lower_seen and lower_seen[low] != rel:
                case_collisions.append((lower_seen[low], rel))
            lower_seen[low] = rel
            full = os.path.join(dirpath, f)
            try:
                st = os.lstat(full)
            except OSError as exc:
                rows.append({"path": rel, "size": "", "mtime_utc": "", "hash_status": f"stat-error:{exc.errno}"})
                continue
            is_link = os.path.islink(full)
            cat, rule, note = classify(rel, rel in tracked)
            rows.append(
                {
                    "path": rel,
                    "top_level": rel.split("/")[0],
                    "ext": os.path.splitext(f)[1].lower(),
                    "size": st.st_size,
                    "mtime_utc": datetime.fromtimestamp(st.st_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "git_tracked": "Y" if rel in tracked else "N",
                    "category": cat,
                    "rule": rule,
                    "note": note,
                    "is_symlink": "Y" if is_link else "N",
                    "_full": full,
                }
            )

    # Classify now that every file is known: environment roots are directories holding a pyvenv.cfg.
    global ENV_ROOTS
    ENV_ROOTS = tuple(r["path"].rsplit("/", 1)[0] + "/" for r in rows if r["path"].endswith("/pyvenv.cfg"))
    for r in rows:
        if "category" in r:
            r["category"], r["rule"], r["note"] = classify(r["path"], r["git_tracked"] == "Y")

    print(f"enumerated {len(rows)} files; hashing...", flush=True)
    hashable = [r for r in rows if "_full" in r and r["is_symlink"] == "N"]
    todo = []
    for r in hashable:
        c = cache.get(r["path"])
        if c and c[0] == str(r["size"]) and c[1] == r["mtime_utc"]:
            r["sha256"], r["hash_status"] = c[2], "ok"
        else:
            todo.append(r)
    print(f"reused {len(hashable) - len(todo)} cached hashes; hashing {len(todo)}", flush=True)
    with ThreadPoolExecutor(max_workers=8) as ex:
        for r, (digest, status) in zip(todo, ex.map(lambda r: sha256_of(r["_full"]), todo)):
            r["sha256"], r["hash_status"] = digest, status
    for r in rows:
        if str(r.get("hash_status", "")).startswith("error:FileNotFoundError"):
            r["hash_status"] = "vanished-during-run"  # file changed under us: a concurrent writer is active

    by_hash: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        if r.get("sha256") and r.get("size") not in ("", 0):
            by_hash[r["sha256"]].append(r)
    groups = [(h, rs) for h, rs in by_hash.items() if len(rs) > 1]
    groups.sort(key=lambda g: -(int(g[1][0]["size"]) * (len(g[1]) - 1)))
    for gid, (h, rs) in enumerate(groups, start=1):
        for r in rs:
            r["dup_group"], r["dup_count"] = f"D{gid:05d}", len(rs)

    cols = ["path", "top_level", "ext", "size", "mtime_utc", "git_tracked", "category", "rule", "note",
            "is_symlink", "sha256", "hash_status", "dup_group", "dup_count"]
    with open(os.path.join(OUT, "INVENTORY.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: r["path"].lower()))

    redundant_bytes = 0
    with open(os.path.join(OUT, "DUPLICATE_GROUPS.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["dup_group", "sha256", "size", "copies", "redundant_bytes", "top_levels", "example_paths(<=8)"])
        for gid, (h, rs) in enumerate(groups, start=1):
            size = int(rs[0]["size"])
            redundant_bytes += size * (len(rs) - 1)
            w.writerow([f"D{gid:05d}", h, size, len(rs), size * (len(rs) - 1),
                        ";".join(sorted({r["top_level"] for r in rs})), " | ".join(r["path"] for r in rs[:8])])

    cat_counts: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for r in rows:
        if r.get("category"):
            cat_counts[r["category"]][0] += 1
            cat_counts[r["category"]][1] += int(r["size"] or 0)
    summary = {
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "project_root": ROOT,
        "files_inventoried": len(rows),
        "bytes_inventoried": sum(int(r["size"] or 0) for r in rows),
        "skipped_trees": sorted(SKIP_ROOT_DIRS),
        "nested_git_repositories_not_enumerated": sorted(nested_repos),
        "junction_or_symlink_aliases_not_descended": sorted(junction_aliases, key=lambda a: a["path"]),
        "git_tracked_files": sum(1 for r in rows if r.get("git_tracked") == "Y"),
        "hash_errors": [r["path"] for r in rows if r.get("hash_status", "ok") not in ("ok",)][:50],
        "hash_error_count": sum(1 for r in rows if r.get("hash_status", "ok") != "ok"),
        "case_insensitive_path_collisions": case_collisions[:50],
        "category_counts_bytes": {k: {"files": v[0], "bytes": v[1]} for k, v in sorted(cat_counts.items())},
        "duplicate_groups": len(groups),
        "duplicate_redundant_files": sum(len(rs) - 1 for _, rs in groups),
        "duplicate_redundant_bytes": redundant_bytes,
    }
    with open(os.path.join(OUT, "INVENTORY_SUMMARY.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
    print(json.dumps({k: v for k, v in summary.items() if k not in ("hash_errors",)}, indent=2)[:3500])


if __name__ == "__main__":
    main()
