# Supplied V6 review — December 1, 2026

Source ZIP SHA256: `d4143f7aa3e70dc403290efc4985cd1c78c4adc59d7fb82d8adcfb64d411864b`.

Rebuilt supplied fastRhockey features from 20,814 games. Replayed frozen V6 parameters on 3,059 matched games, October 4, 2024–November 30, 2026. All 63 supplied tests passed. Current reference uses chronological monthly team/goalie refits. No prices entered forecasts. Detailed metrics and day-block bootstrap intervals: v6-comparison-dec1.json.

| Metric | Current reference | V6 actual lineup | V6 previous lineup |
|---|---:|---:|---:|
| Winner log loss (lower better) | 0.66956 | 0.66909 | 0.67054 |
| Winner Brier | 0.23858 | 0.23833 | 0.23905 |
| Exact-score log loss | 3.65479 | 3.65337 | 3.65756 |
| Winner accuracy | 57.63% | 57.80% | 57.76% |

No convincing replacement benefit. Actual dressed skaters are optimistic for early scans. Both replays know actual goalies. Current score distributions interpolate an existing 100,000-draw/cell grid (23x23, 0.5 start, 0.3 step; no clipping), and omit production skater adjustments. Previously inspected historical seasons: exploratory, not a pristine holdout or live betting-return test.

Adopt a reporting objective: publish the highest-mass exact score consistent with the forecast winner, its unconditional probability and top-3/top-5 joint mass from each fresh production simulation. Preserve the primary minimum-expected-absolute-error score and bet gates. Current reference modal exact hits: 7.81% versus 7.13% minimum-error picks. These optimize different objectives; this does not establish better winner accuracy. Daily prospective tracking compares both with finals, one last genuinely pregame record per event/model. No historical modal predictions reconstructed into the prospective record.

Do not mix V6 coefficients into MoneyPuck inputs: V6 expects 5v5 per-60 xG/shots, proxy power-play exposures and all-situations save percentage. Do not use the canned December 1 slate/lineups, unvalidated 85/15 starter mixture, or truncated totals vector (omits totals above 15). Its deterministic chain is a finite time-grid approximation, not an unrestricted continuous-time exact solver. Fitted late-game coefficients remain research candidates pending compatible live feeds and prospective validation.
