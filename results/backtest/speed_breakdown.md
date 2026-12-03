# Speed breakdown: dual vs conic solver inside the backtest

Robust mean-variance backtest over the last 24 monthly rebalances (504-day window, 10 stocks), same outer optimiser (SLSQP), inner worst case solved two ways.

| | dual | conic solver (CVXPY + Clarabel) | ratio |
|---|---|---|---|
| whole backtest | 0.7 s | 56.7 s | 83x |
| worst cases evaluated | 316 | 522 | 1.65x |
| time per worst case | 2.0 ms | 107.7 ms | 53x |
| largest weight difference | | | 2e-04 |

The end-to-end gain is the product of two effects: each conic solve on the backtest's own problems is much slower than the dual (more than on the random windows of the per-call benchmark in summary.md), and the outer optimiser asks for more of them, plausibly because the conic solutions are less precise and give noisier gradients. The dual's total is under a second, so the end-to-end ratio is sensitive to timing noise: 61x, 66x and 83x in three runs; the counts of worst cases are exactly reproducible.
