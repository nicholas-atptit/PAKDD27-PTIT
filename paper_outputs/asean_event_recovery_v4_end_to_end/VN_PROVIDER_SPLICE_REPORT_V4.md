# Vietnam Provider-Splice Report V4

V4 re-audited all 26 V3-confirmed Vietnam jumps. They occur as synchronized provider transitions across 13 securities on 26 January 2017 with paired reversals on 2 February 2017. The close ratios span a broad roughly 1,000x--1,900x family and differ materially across securities; OHLC behavior and provider labels support a common source-splice mechanism, not a single common adjustment factor.

The deterministic decision is to quarantine the isolated incompatible Yahoo rows in any derivative view. No raw row is edited and no per-ticker hand rescaling is performed. Vietnam still fails because the remaining local KBS/vnstock OHLC does not have verified corporate-action-adjusted semantics. Volume behavior is not testable in the canonical V8 input because it contains no volume field.
