# Price Reconstruction Policy V4

Raw fields are immutable. An analysis field may be derived only from a documented provider-adjusted series or from action terms independently verified by an authoritative source. V4 uses the frozen Yahoo `Adj Close / Close` factor and applies it proportionally to raw open, high, low, and close; raw volume is never rescaled. Rows with invalid factors are excluded.

Yahoo documents Adjusted Close as incorporating applicable split and dividend-distribution adjustments using split/dividend multipliers. This supports the label **documented split- and distribution-adjusted vendor price**, not an exchange-certified corporate-action master and not an unrestricted claim of shareholder total-return wealth. Source: [Yahoo Help](https://help.yahoo.com/kb/SLN28256.html).

The canonical V8 raw OHLC is never overwritten. Suspended or missing sessions are never imputed. Provider splices are quarantined unless a single source-level factor is independently proven. Identity breaks, including new TRUE after the TRUEE/DTAC amalgamation, are not bridged by a scale factor.

Primary terminology, if analysis is eventually authorized, is **price-level recovery**. A clean-return wealth fallback and total-return robustness remain blocked unless their return semantics are separately established.
