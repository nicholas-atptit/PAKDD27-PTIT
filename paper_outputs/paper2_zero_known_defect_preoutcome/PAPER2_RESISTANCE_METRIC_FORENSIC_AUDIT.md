# Resistance metric forensic audit

- Implementation: `scripts/event_recovery/paper_split/recovery_math.py::drawdown_path` and `max_drawdown`.
- Input: a strictly post-event vector of valid observed analysis closes, already truncated at the earliest permitted censor boundary and horizon, plus the strictly pre-event reference price.
- Implemented path: `L_i(h) = P_i(h) / P_i^0 - 1`.
- Implemented scalar: `min_h L_i(h)`.
- Tie behavior: the scalar is identical across ties; deterioration separately selects the first minimum.
- Event session: excluded. The first valid observed session strictly after the effective event session is `h=1`.
- Censoring: not inferred inside `max_drawdown`; the caller must pass a correctly truncated path.
- Exact manuscript term: **maximum reference-relative loss**.

The Python function name `max_drawdown` is retained for API compatibility, but the manuscript does not call the quantity conventional maximum drawdown. Conventional peak-to-trough drawdown would require a changing prior peak and is not implemented here. Source SHA-256 after the pre-outcome parity correction: `442506937a61aed8aa7e7eca8ec783c3098c2a5c73dd39a828ec92dbee5472f4`.
