# V8 semantic-validation policy

Frozen before V8 document retrieval and semantic adjudication on 2026-08-24. Event existence, category, sign, materiality, and primary status may use only contemporaneous non-price evidence. Evidence priority is official full document, official detailed metadata, issuer IR release, regulator notice, authoritative filing summary, linked reputable secondary coverage, then title-only metadata.

Every feasible V7 `NOT_ASSESSABLE`, `SECONDARY_EVENT`, and primary candidate is reviewed; ambiguous update/duplicate rejections are also reviewed. Primary statuses are `PRIMARY_SHOCK_FULL_DOCUMENT` and, only when QA permits, `PRIMARY_SHOCK_HIGH_CONFIDENCE_METADATA`. Every primary must be firm-specific, contemporaneously documented, non-routine, potentially economically material under the frozen ontology, timestamp-resolved, evidence-traceable, and cluster-resolved.

`TRUE` requires all feasible ambiguous reviews complete, zero price-derived labels, zero unresolved primary update chains, at least 600 stratified QA labels, agreement and Cohen's kappa at least 0.80, primary precision and recall at least 0.90, false-primary and false-nonprimary rates at most 5%, and explicit Vietnam assessment. `PASS_WITH_WARNINGS` permits bounded document unavailability with at least 600 QA labels, agreement at least 0.80, kappa at least 0.70, primary precision at least 0.85, false-primary rate at most 10%, all primaries traceable, and no unresolved primary cluster. Otherwise the gate is `FALSE`.

Reviewer types are reported honestly as `HUMAN`, `MODEL_ASSISTED`, `DETERMINISTIC_RULE`, or `SECOND_INDEPENDENT_MODEL_PASS`.

