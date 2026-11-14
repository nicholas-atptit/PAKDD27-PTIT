# Input dependency graph

Derived by reading the code, not inferred from file names.

```
licensed vendor panel  (security-day OHLCV + corporate actions)
        |
        v  price_qc.classify(params, suspension evidence)
validity_class per security-day  (CLOCK_CLASSES = VALID_TRADED_OBSERVATION,
                                  VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE)
        |
        +--> market_calendars()  --> effective_session(disclosure ts, cutoff, calendar)
        |
        v
reviewed registry (359 records, 5 axes) --e4_registry--> active candidates (46)
        |                                                   |
        |                                     gates: semantic, canonical
        v
e4_measure.boundaries(active set) -> next-event boundary per event
        |
        v
reference price = last clock-valid close strictly before effective_session
        |
        v
observed path = dates in (session, boundary) with valid clock, cut at first
                CORPORATE_ACTION_UNRESOLVED
        |
        v
estimands: MRL = min(close/ref - 1); recovery = first close >= ref;
          KM from (duration, recovered); RMST = integral of KM step function
        |
        v
outcome cohort (34 events) --> matched pairs (18) / survival table / bootstrap
```

## Configuration that changes the numbers

- `historical_qc_params_v1_1.json`: `reference_max_staleness_sessions = 5` (a reference older
  than 5 sessions removes the event), `relapse_window = 20`, `relapse_threshold = 0.95`.
- `final_analysis_v1.json`: horizons 20/40/60/100, diagnostic horizons 1/2/5/10,
  `support_floor_at_horizon = 10`, `cluster_bootstrap_reps = 2000`, seed 2026110301.
- Gate order inside `measure()`: semantic -> canonical -> price_clock -> reference ->
  corp_action -> boundaries. Order matters for the ablations.

## What is NOT recoverable

- No standalone trading-session calendar file exists. Sessions come from the panel's date
  index per market. This is a methodological dependency, not a missing input: the calendar is
  reproducible from the panel, but it cannot be audited independently of it.
- The licensed panel cannot be redistributed and is therefore absent from the publication branch.
