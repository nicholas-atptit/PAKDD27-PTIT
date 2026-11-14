# R1 - Leave-one-security-out robustness

Baseline (event-weighted): n=34, securities=27, median MRL=-0.169953, Recovery@20=0.9412, Recovery@40=0.9706, Recovery@100=NOT IDENTIFIED (risk set exhausted).

Duplicate identical paths collapsed: event-weighted n=34 vs episode-weighted n=33.

## Scenario range (event-weighted)

| statistic | baseline | min across 27 omissions | max | securities with change |
|---|---|---|---|---|
| mrl_full_median | -0.169953 | -0.178068 | -0.138020 | 26/27 |
| mrl_full_mean | -0.165791 | -0.175201 | -0.153781 | 27/27 |
| km_rec_20 | 0.941176 | 0.933333 | 0.969697 | 27/27 |
| km_rec_40 | 0.970588 | 0.966667 | 1.000000 | 27/27 |
| km_rec_60 | 0.970588 | 0.966667 | 1.000000 | 27/27 |
| rmst20 | 4.294118 | 3.818182 | 4.500000 | 27/27 |
| rmst60 | 5.676471 | 4.125000 | 5.968750 | 27/27 |

## Identification

Recovery@100 is not identified in any of the 31 scenarios: the largest observed duration is 60 with S>0, so the risk set is exhausted by censoring.
Recovery@60 is identified at S(t_max)=0.0294 only because the KM curve reaches its last event at t=60;
the 60-day estimate therefore sits exactly at the boundary of support and should not be read as a 60-day horizon rate.
