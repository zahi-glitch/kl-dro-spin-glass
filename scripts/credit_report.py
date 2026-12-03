"""Credit portfolio risk report: Basel IRB check, a corporate loan book, and rare losses by importance sampling.

Writes results/credit/{summary.md, results.json, loss_distribution.png, rare_events.png}.

    pip install -e ".[backtest]"           # matplotlib; the C++ core builds if a compiler is available
    python scripts/credit_report.py        # about 5 minutes with the C++ engine
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from tapdual import credit as cr  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "results" / "credit"
ENGINE = "cpp" if cr.HAS_CPP else "numpy"


def pct(v, d=2):
    return f"{100 * v:.{d}f}%"


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    res, lines = {"engine": ENGINE}, ["# Credit portfolio risk report", "",
                                      f"Gaussian one-factor (Vasicek) model, the model behind the Basel IRB formula. "
                                      f"Simulation engine: {'C++ (pybind11)' if ENGINE == 'cpp' else 'NumPy'}.", ""]

    # 1. Basel IRB check ----------------------------------------------------------------------------------
    pds = np.array([0.0003, 0.001, 0.003, 0.01, 0.03, 0.10])
    rho = cr.basel_correlation(pds)
    k = cr.irb_capital(pds, 0.45, rho)
    rows = []
    for pd_, r_, k_ in zip(pds, rho, k):
        big = cr.homogeneous_portfolio(5000, pd_, r_, lgd=0.45)
        L = cr.simulate(big, 100_000, seed=1, engine=ENGINE)
        q_mc = float(np.quantile(L, 0.999))
        rows.append((pd_, r_, k_, cr.asrf_quantile(big, 0.999) - big.expected_loss(), q_mc - big.expected_loss()))
    res["irb"] = [dict(zip(["pd", "rho", "K_formula", "UL_asrf", "UL_mc"], map(float, r))) for r in rows]
    lines += ["## 1. Check against the Basel IRB formula", "",
              "Capital per unit of exposure (LGD 45%, corporate correlation, 99.9%, no maturity adjustment): the IRB "
              "formula against the unexpected loss (99.9% quantile minus expected loss) simulated for a portfolio of "
              "5,000 equal loans (100,000 scenarios).", "",
              "| PD | asset correlation | IRB capital K | simulated, 5,000 loans |", "|---|---|---|---|"]
    for pd_, r_, k_, _, ul in rows:
        lines.append(f"| {pct(pd_)} | {pct(r_, 1)} | {pct(k_)} | {pct(ul)} |")
    lines += ["", "The formula is the limit of infinitely many small loans; 5,000 loans come close, which checks both "
              "the simulation and the formula.", ""]

    # 2. A corporate loan book ----------------------------------------------------------------------------
    p = cr.example_portfolio(500, seed=0)
    w = p.ead / p.ead.sum()
    n_big = 1_000_000 if ENGINE == "cpp" else 200_000
    t = time.time()
    L = cr.simulate(p, n_big, seed=2, engine=ENGINE)
    t_sim = time.time() - t
    var999, es999 = cr.var_es(L, 0.999)
    asrf = cr.asrf_quantile(p, 0.999)
    res["book"] = {"names": p.size, "effective_names": float(1 / np.sum(w ** 2)), "largest_share": float(w.max()),
                   "expected_loss": p.expected_loss(), "var999": var999, "es999": es999, "asrf999": asrf,
                   "scenarios": n_big, "seconds": t_sim}
    lines += ["## 2. A corporate loan book", "",
              f"{p.size} loans rated from AA to CCC, unequal sizes (effective number of names "
              f"{1 / np.sum(w ** 2):.0f}, largest loan {pct(w.max(), 1)} of the book), LGD 45%, Basel correlations. "
              f"{n_big:,} scenarios in {t_sim:.1f} s.", "",
              "| expected loss | VaR 99.9% | ES 99.9% | VaR 99.9%, infinitely granular (IRB) | concentration add-on |",
              "|---|---|---|---|---|",
              f"| {pct(p.expected_loss())} | {pct(var999)} | {pct(es999)} | {pct(asrf)} | {pct(var999 - asrf)} |", "",
              "The add-on is what the IRB formula misses because the book is not infinitely granular: a few large loans "
              "make the tail heavier.", ""]

    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.hist(100 * L, bins=200, color="#8fa8c8", log=True)
    for v, lab, col in [(p.expected_loss(), "expected loss", "#3b8b5a"), (var999, "VaR 99.9%", "#d1495b"),
                        (es999, "ES 99.9%", "#7a1f2b")]:
        ax.axvline(100 * v, color=col, lw=1.6, ls="--", label=f"{lab}: {pct(v)}")
    ax.set_xlabel("one-year loss, % of the book"); ax.set_ylabel("scenarios (log scale)")
    ax.set_title(f"Loss distribution of a {p.size}-loan corporate book ({n_big:,} scenarios)")
    ax.legend(fontsize=9, frameon=False); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(OUT / "loss_distribution.png", dpi=130); plt.close(fig)

    # 3. Rare losses: plain Monte Carlo vs importance sampling ---------------------------------------------
    x = float(np.quantile(L, 0.9999))                 # a loss reached about once in 10,000 years
    mu = cr.factor_shift(p, x)
    Li, Wi = cr.simulate_tilted(p, x, 400_000, seed=4, mu=mu, engine=ENGINE)
    p_ref, se_ref = cr.tail_probability(Li, x, Wi)
    ns = np.array([1_000, 2_000, 5_000, 10_000, 20_000, 50_000])
    plain_err, is_err = [], []
    for n in ns:
        e_p, e_i = [], []
        for seed in range(20):
            e_p.append(cr.tail_probability(cr.simulate(p, int(n), seed=100 + seed, engine=ENGINE), x)[0])
            e_i.append(cr.tail_probability(*cr.simulate_tilted(p, x, int(n), seed=200 + seed, mu=mu,
                                                               engine=ENGINE)[:1], x,
                                           cr.simulate_tilted(p, x, int(n), seed=200 + seed, mu=mu,
                                                              engine=ENGINE)[1])[0])
        plain_err.append(np.sqrt(np.mean((np.array(e_p) - p_ref) ** 2)) / p_ref)
        is_err.append(np.sqrt(np.mean((np.array(e_i) - p_ref) ** 2)) / p_ref)
    w_hit = (Li > x + 1e-12) * Wi
    var_plain = p_ref * (1 - p_ref)
    vrf = var_plain / w_hit.var(ddof=1)
    v_is, es_is = cr.var_es(Li, 0.9999, Wi)
    res["rare"] = {"x": x, "mu": mu, "p": p_ref, "p_se": se_ref, "variance_reduction": float(vrf),
                   "n": ns.tolist(), "plain_rel_error": list(map(float, plain_err)),
                   "is_rel_error": list(map(float, is_err)), "var9999_is": v_is, "es9999_is": es_is,
                   "var9999_plain": float(np.quantile(L, 0.9999))}
    lines += ["## 3. Rare losses: importance sampling by exponential tilting", "",
              f"Probability of losing more than {pct(x)} of the book (about the 99.99% quantile). "
              f"Reference from 400,000 tilted scenarios: P = {p_ref:.2e} ± {se_ref:.1e}. "
              f"Factor shift mu = {mu:.2f} (a severe recession), then the default probabilities are tilted "
              f"exponentially to make that loss typical (Glasserman and Li, 2005).", "",
              "Relative error of the estimate (root mean square over 20 repetitions):", "",
              "| scenarios | " + " | ".join(f"{n:,}" for n in ns) + " |", "|---" * (len(ns) + 1) + "|",
              "| plain Monte Carlo | " + " | ".join(f"{100 * e:.0f}%" for e in plain_err) + " |",
              "| importance sampling | " + " | ".join(f"{100 * e:.1f}%" for e in is_err) + " |", "",
              f"Variance reduction factor: **{vrf:,.0f}**: one tilted scenario is worth about {vrf:,.0f} plain ones "
              f"for this probability. The same weighted scenarios give VaR 99.99% = {pct(v_is)} "
              f"and ES 99.99% = {pct(es_is)}. The plain estimate, {pct(res['rare']['var9999_plain'])}, rests on only "
              f"about {int(round(n_big * 1e-4))} of its {n_big:,} scenarios; since P(L > {pct(x)}) = {p_ref:.2e} is "
              "above 1e-4, the true quantile is indeed a little higher.", "",
              "The tilt is Cramer's change of measure from large deviations: the model closest in relative entropy "
              "under which the rare loss is typical, the same Gibbs tilt as the KL worst case elsewhere in this "
              "repository.", ""]

    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.loglog(ns, 100 * np.array(plain_err), "o-", color="#8a8983", label="plain Monte Carlo")
    ax.loglog(ns, 100 * np.array(is_err), "o-", color="#2a78d6", label="importance sampling (tilted)")
    ax.set_xlabel("scenarios"); ax.set_ylabel("relative error, %")
    ax.set_title(f"Estimating P(loss > {pct(x, 1)}) = {p_ref:.1e}")
    ax.legend(frameon=False, fontsize=9); ax.grid(alpha=0.3, which="both")
    fig.tight_layout(); fig.savefig(OUT / "rare_events.png", dpi=130); plt.close(fig)

    # 4. C++ vs NumPy ---------------------------------------------------------------------------------------
    if cr.HAS_CPP:
        timing = {}
        for eng in ("cpp", "numpy"):
            t = time.perf_counter(); cr.simulate(p, 200_000, seed=7, engine=eng); a = time.perf_counter() - t
            t = time.perf_counter(); cr.simulate_tilted(p, x, 20_000, seed=7, mu=mu, engine=eng)
            b = time.perf_counter() - t
            timing[eng] = (a, b)
        res["timing"] = timing
        lines += ["## 4. C++ core against NumPy", "",
                  f"Same model, same {p.size}-loan book (`src/tapdual/_credit.cpp` against the vectorised NumPy "
                  "reference in `credit.py`):", "",
                  "| task | C++ | NumPy | speed-up |", "|---|---|---|---|",
                  f"| 200,000 plain scenarios | {timing['cpp'][0]:.2f} s | {timing['numpy'][0]:.2f} s | "
                  f"{timing['numpy'][0] / timing['cpp'][0]:.1f}x |",
                  f"| 20,000 tilted scenarios (one saddle-point solve each) | {timing['cpp'][1]:.2f} s | "
                  f"{timing['numpy'][1]:.2f} s | {timing['numpy'][1] / timing['cpp'][1]:.1f}x |", "",
                  "Plain simulation is mostly random-number generation, which NumPy already does in compiled code; "
                  "the C++ core pays off in importance sampling, where every scenario needs its own saddle-point "
                  "solve.", ""]

    (OUT / "summary.md").write_text("\n".join(lines) + "\n")
    json.dump(res, open(OUT / "results.json", "w"), indent=2, default=float)
    print("\n".join(lines))
    print(f"written to {OUT} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
