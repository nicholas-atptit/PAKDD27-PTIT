"""Build GRAMMAR_CORRECTED_MANUSCRIPT.docx with the identical pipeline used for the baseline
(CLAUDE_FULL_AUDIT_20261101T030101/scripts/build_manuscript.py), so that a Word comparison
against the baseline DOCX shows only the language corrections."""
from __future__ import annotations

import importlib.util
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
AUDIT = WS.parent / "CLAUDE_FULL_AUDIT_20261101T030101"

spec = importlib.util.spec_from_file_location("baseline_build", AUDIT / "scripts" / "build_manuscript.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
m.BASE = AUDIT                      # figures are read from the audit's figures/ directory
m.WORK = WS / "work" / "build"      # all intermediate files stay in this workspace
m.WORK.mkdir(parents=True, exist_ok=True)

text = (WS / "work" / "GRAMMAR_CORRECTED_MANUSCRIPT.md").read_text(encoding="utf-8")
ref = m.reference_docx()
m.build(text, WS / "GRAMMAR_CORRECTED_MANUSCRIPT.docx", ref)
print("built", WS / "GRAMMAR_CORRECTED_MANUSCRIPT.docx")
