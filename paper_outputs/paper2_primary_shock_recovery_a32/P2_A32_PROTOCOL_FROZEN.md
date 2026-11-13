# P2-A3.2 frozen pre-outcome protocol

Release: `P2_A32_VIETNAMESE_SEMANTIC_BRIDGE`  
Frozen: `2026-08-27T08:00:00+00:00`  
Parent V7 semantic rules: `FROZEN_V7_UNCHANGED`

This release repairs the Vietnamese source-to-semantic-input bridge only. The
PRIMARY_SHOCK ontology, class definitions, semantic thresholds, materiality,
clustering, update-chain, census, timing, reference-price, overlap, recovery,
and relapse rules remain unchanged. The classifier cannot receive price,
return, recovery, drawdown, relapse, or future-market fields.

The protocol was written and hashed before any A3.2 population classification.
Vietnamese path A maps source expressions to existing V7 concepts. Independent
path B creates a recorded deterministic English semantic normalization. Both
paths call the frozen V7 classifier independently. A keyword or concept match
is evidence only and never directly assigns PRIMARY_SHOCK.

Attachment OCR is permitted only with an installed Vietnamese-capable engine.
No such engine is assumed. Scanned evidence therefore fails closed as
`FULL_DOCUMENT_TEXT_UNAVAILABLE_OCR_REQUIRED` when Vietnamese OCR is absent.
