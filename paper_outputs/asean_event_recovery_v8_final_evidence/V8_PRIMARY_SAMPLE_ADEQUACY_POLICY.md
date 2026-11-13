# V8 primary-sample adequacy policy

Frozen before event-price outcomes on 2026-08-24. Adequacy is assessed on the technically eligible sample before global authorization gates and may not be inferred from total N alone.

`PRIMARY_RECOVERY_SAMPLE_ADEQUATE_V8 = TRUE` requires at least 100 primary events overall; at least 20 events and 10 unique securities in every mandatory market; at least four represented event years in every market; no issuer contributing more than 20% of the total sample; at least two event categories in every market; at least 10 at-risk observations per market at session 100 or an anticipated 95% binomial half-width at Recovery@100 no greater than 0.25; and adequate recovery-event support for any fitted model. Vietnam must satisfy the same requirements and may not be token representation.

Models are reduced or not run when effective recovery events provide fewer than 10 events per fitted parameter. The gate is `FALSE` if any required market fails; there is no three-market fallback.

