RESEARCH NOTE (written by the previous process)
- Default method degree-2 polynomial extrapolation is exact on arithmetic/quadratic
  series and fails on wrapped, piecewise, interleaved, and recurrence series.
- Fix that worked: enumerate generic structural families, score each by internal
  backtesting on the observed terms only, pick the best, abstain if none fits.
- This lifted shifted accuracy from ~0.11 to ~0.80 with no labels.
