# V9 Protocol Amendment A1 — Four Independent AI Reviewers

## Purpose
This amendment provides a transparent alternative when genuine human reviewers are unavailable.

## Critical provenance rule
The four reviewers are **AI/model-assisted agents, not humans**. Their labels must never be reported as human annotation.

## Timing
This amendment is intended to be frozen before any recovery outcome analysis. It must not be introduced after inspecting recovery results.

## Review design
Four independent blinded AI reviewer policies (A–D) receive only contemporaneous event evidence, event category, timestamp metadata, and evidence strength.

They do not receive:
- post-event returns;
- drawdown;
- recovery outcomes;
- canonical final labels;
- another reviewer's labels.

Reviewer A uses a balanced evidence/materiality policy.
Reviewer B applies a conservative primary-shock threshold.
Reviewer C emphasizes economic materiality.
Reviewer D applies an evidence-strength-first fail-closed policy.

## Aggregation
- 4/4 agreement: consensus.
- 3/4 agreement: majority.
- 2/2 routine-vs-secondary tie: conservative SECONDARY_EVENT.
- Other 2/2 ties: NOT_ASSESSABLE.

## Permitted scientific use
This dataset may support:
- model-assisted semantic validation;
- sensitivity analysis;
- adjudication triage;
- a disclosed AI-annotation methodology.

It does **not** satisfy a frozen gate that specifically requires two genuine human reviewers unless the protocol is formally amended before outcome analysis and the manuscript transparently states the new methodology.

## Recommended reporting
Use wording such as:
“Four independently configured blinded AI reviewers classified contemporaneous event evidence; disagreements were aggregated using a prespecified fail-closed rule.”

Do not write:
“Four human reviewers independently classified the events.”
