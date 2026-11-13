# Price Semantics Report V3

The canonical price input contains 604,422 raw OHLC rows for
257 securities. It does not document split-adjusted,
dividend-adjusted, or total-return semantics. Therefore a field named `close` cannot
be treated as shareholder-wealth recovery, and all 257 securities fail closed as
`UNRESOLVED`.

The audit identified 91 absolute close-to-close jumps of at least
40%. Of these, 26
are confirmed synchronized provider-scale discontinuities and
65 remain unresolved.
An event announcement date without a verified ex-date and adjustment factor is not
used to rewrite a price. Provider action metadata is retained as diagnostic evidence
but is not treated as an authoritative adjustment instruction.

| market | PRICE_CORPORATE_ACTION_STATUS | securities | large_jumps | confirmed_data_errors | unresolved_jumps |
| --- | --- | --- | --- | --- | --- |
| Indonesia | UNRESOLVED | 40 | 0 | 0 | 0 |
| Malaysia | UNRESOLVED | 42 | 0 | 0 | 0 |
| Philippines | UNRESOLVED | 44 | 62 | 0 | 62 |
| Thailand | UNRESOLVED | 83 | 2 | 0 | 2 |
| Vietnam | UNRESOLVED | 48 | 27 | 26 | 1 |

No `RECOVERY_PRICE_PANEL_V3` was created because the price readiness gate is false.
Raw-price recovery would not equal shareholder-wealth recovery when distributions
are unadjusted. Suspended observations are not imputed, and any later recovery study
must count exchange trading sessions rather than calendar days.
