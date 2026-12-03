"""Why the dual makes the whole robust backtest ~60x faster when one worst case at 504 days is only ~10x faster.

Runs the robust mean-variance backtest over the last 24 monthly rebalances twice, with the inner worst case
solved by the Parisi-type dual and by a generic conic solver (CVXPY + Clarabel), and counts how many worst
cases the outer optimiser asks for and how long each takes. Writes results/backtest/speed_breakdown.md.

    pip install -e ".[backtest]"
    python scripts/speed_breakdown.py      # about 1 minute
"""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import pandas as pd

import tapdual.backtest as bt
from tapdual.backtest import DATA, FULL_HISTORY, Strategy, backtest

GAMMA, RHO, TAU, REBALANCES = 0.05, 0.05, 0.1, 24
OUT = Path(__file__).resolve().parents[1] / "results" / "backtest" / "speed_breakdown.md"


def main():
    prices = pd.read_csv(DATA, parse_dates=[0], index_col=0)[FULL_HISTORY].dropna()
    P = prices.to_numpy()
    dates, R = prices.index[1:], 100 * (P[1:] / P[:-1] - 1)
    D, RR = dates[-504 - 21 * REBALANCES:], R[-504 - 21 * REBALANCES:]

    stats = {}

    def counted(name, f):
        def g(*a, **k):
            t = time.perf_counter()
            out = f(*a, **k)
            s = stats.setdefault(name, [0, 0.0])
            s[0] += 1
            s[1] += time.perf_counter() - t
            return out
        return g

    bt.robust_mean_variance_objective = counted("dual", bt.robust_mean_variance_objective)
    bt.robust_mean_variance_objective_conic = counted("conic", bt.robust_mean_variance_objective_conic)
    total, weights = {}, {}
    for name, kind in (("dual", "robust_mv"), ("conic", "robust_mv_conic")):
        t = time.perf_counter()
        res = backtest(Strategy(name, kind, gamma=GAMMA, rho=RHO, tau=TAU), D, RR)
        total[name] = time.perf_counter() - t
        weights[name] = res.weights
    calls = {k: v[0] for k, v in stats.items()}
    per_call = {k: v[1] / v[0] for k, v in stats.items()}

    text = "\n".join([
        "# Speed breakdown: dual vs conic solver inside the backtest", "",
        f"Robust mean-variance backtest over the last {REBALANCES} monthly rebalances (504-day window, 10 stocks), "
        "same outer optimiser (SLSQP), inner worst case solved two ways.", "",
        "| | dual | conic solver (CVXPY + Clarabel) | ratio |", "|---|---|---|---|",
        f"| whole backtest | {total['dual']:.1f} s | {total['conic']:.1f} s | {total['conic'] / total['dual']:.0f}x |",
        f"| worst cases evaluated | {calls['dual']} | {calls['conic']} | {calls['conic'] / calls['dual']:.2f}x |",
        f"| time per worst case | {1e3 * per_call['dual']:.1f} ms | {1e3 * per_call['conic']:.1f} ms | "
        f"{per_call['conic'] / per_call['dual']:.0f}x |",
        f"| largest weight difference | | | {np.abs(weights['dual'] - weights['conic']).max():.0e} |", "",
        "The end-to-end gain is the product of two effects: each conic solve on the backtest's own problems is "
        "much slower than the dual (more than on the random windows of the per-call benchmark in summary.md), "
        "and the outer optimiser asks for more of them, plausibly because the conic solutions are less precise "
        "and give noisier gradients. The dual's total is under a second, so the end-to-end ratio is sensitive "
        "to timing noise and varies between runs; the counts of worst cases are exactly reproducible.", ""])
    OUT.write_text(text)
    print(text)


if __name__ == "__main__":
    main()
