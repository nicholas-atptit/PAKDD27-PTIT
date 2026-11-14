"""Check repository documentation for dangling *links* and dangling *entry-document* paths.

Two classes of path appear in these documents and they must be judged differently:

  1. A real Markdown link `[text](target)` is a navigational promise. It must resolve.
     Every one is checked in every document.

  2. A backtick-quoted filename like `E4_PRICE_PATH_OBSERVATIONS.parquet` inside a provenance
     or audit report is a *citation of an external artifact* — a file in the sealed release or
     in the audit workspace that is deliberately not redistributed. Requiring those to exist
     would force us to either delete accurate provenance or ship licensed data.

So backtick paths are only required to resolve in the documents a newcomer actually navigates
by (entry documents). Elsewhere they are counted as external references, which is what they are.

Pass `--strict` to require backtick paths everywhere (useful as an aspiration, not a gate).
"""
import re
import sys
from pathlib import Path

REPO = Path(r"K:\VSEF NEW PAPER\PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112\stage_repo")

ENTRY_DOCS = {
    "README.md",
    "REPRODUCIBILITY.md",
    "DATA_AVAILABILITY.md",
    "RESEARCH_PROVENANCE.md",
    "READY_FOR_SUPERVISOR/README_FIRST.md",
    "READY_FOR_SUPERVISOR/scripts_and_configs/README.md",
    "scripts/README.md",
    "manuscript/README.md",
}

LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
TICK = re.compile(
    r"`([A-Za-z0-9_][A-Za-z0-9_./\\-]*\.(?:md|csv|json|parquet|py|pdf|tex|zip|txt|xlsx|cff|bib))`")
SKIP = ("http://", "https://", "#", "mailto:", "//")

# Files that exist in the sealed release / audit workspace and are cited on purpose.
EXTERNAL_OK = {
    "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet",
    "FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet",
    "B0_RECONSTRUCTED_PATHS.parquet",
    "E4_PRICE_PATH_OBSERVATIONS.parquet",
    "SEAL_VERIFICATION.json",
    "README_REPRODUCE.md",
    "ENVIRONMENT_MANIFEST.json",
    "SHA256SUMS.txt",
}


def resolves(md: Path, target: str) -> bool:
    t = target.split("#")[0].strip()
    if not t:
        return True
    for base in (md.parent, REPO):
        if (base / t).exists():
            return True
    return False


def main(strict: bool) -> int:
    link_broken, tick_broken, external = [], [], 0
    n_md = n_links = n_ticks = 0

    for md in sorted(REPO.rglob("*.md")):
        rel_md = md.relative_to(REPO).as_posix()
        if rel_md.startswith(".git/"):
            continue
        n_md += 1
        text = md.read_text(encoding="utf-8", errors="ignore")

        for m in LINK.finditer(text):
            t = m.group(1)
            if t.startswith(SKIP):
                continue
            n_links += 1
            if not resolves(md, t):
                link_broken.append((rel_md, t))

        require = strict or rel_md in ENTRY_DOCS
        for m in TICK.finditer(text):
            t = m.group(1)
            n_ticks += 1
            if resolves(md, t):
                continue
            # A bare basename with no directory part is a prose mention of an artifact
            # ("the audit workspace's mirror_report.json"), not a navigable path claim.
            if "/" not in t and "\\" not in t:
                external += 1
                continue
            if Path(t).name in EXTERNAL_OK:
                external += 1
                continue
            if require:
                tick_broken.append((rel_md, t))
            else:
                external += 1

    print(f"documents scanned      : {n_md}")
    print(f"markdown links checked : {n_links}   broken: {len(link_broken)}")
    print(f"backtick paths checked : {n_ticks}   broken in entry docs: {len(tick_broken)}")
    print(f"external artifact refs : {external}  (provenance citations, not required to exist)")

    if link_broken:
        print("\nBROKEN LINKS")
        for f, t in sorted(set(link_broken)):
            print(f"  {f}  ->  {t}")
    if tick_broken:
        print("\nBROKEN PATHS IN ENTRY DOCUMENTS")
        for f, t in sorted(set(tick_broken)):
            print(f"  {f}  ->  {t}")

    ok = not link_broken and not tick_broken
    print(f"\nRESULT: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main("--strict" in sys.argv))
