"""Credit risk page: a loan book in the Basel IRB model, its tail, and rare losses by exponential tilting."""
from __future__ import annotations

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from evaria import credit as cr

from . import common

RATINGS = {"AA": 0.0003, "A": 0.001, "BBB": 0.003, "BB": 0.01, "B": 0.03, "CCC": 0.10}
PRESETS = {
    "Corporate loan book": dict(m=500, mix=[10, 20, 30, 22, 13, 5], spread=1.0, lgd=0.45),
    "Investment grade, granular": dict(m=1000, mix=[25, 40, 35, 0, 0, 0], spread=0.4, lgd=0.40),
    "High yield, concentrated": dict(m=150, mix=[0, 0, 10, 35, 40, 15], spread=1.4, lgd=0.55),
}
PLAIN_N, TILT_N = (200_000, 20_000) if cr.HAS_CPP else (100_000, 4_000)


def book(m, mix, spread, lgd, corr_scale, seed=0) -> cr.Portfolio:
    rng = np.random.default_rng(seed)
    pds = np.array(list(RATINGS.values()))
    w = np.asarray(mix, dtype=float)
    pd_ = rng.choice(pds, size=m, p=w / w.sum())
    rho = np.minimum(cr.basel_correlation(pd_) * corr_scale, 0.9)
    return cr.Portfolio(pd=pd_, lgd=lgd, ead=rng.lognormal(0.0, spread, size=m), rho=rho)


@st.cache_data(show_spinner=False, max_entries=24)
def plain(m, mix, spread, lgd, corr_scale):
    p = book(m, mix, spread, lgd, corr_scale)
    L = cr.simulate(p, PLAIN_N, seed=1)
    v, e = cr.var_es(L, 0.999)
    w = p.ead / p.ead.sum()
    return dict(L=L, el=p.expected_loss(), var=v, es=e, asrf=cr.asrf_quantile(p, 0.999),
                names=float(1 / np.sum(w ** 2)), largest=float(w.max()))


@st.cache_data(show_spinner=False, max_entries=24)
def rare(m, mix, spread, lgd, corr_scale, x):
    p = book(m, mix, spread, lgd, corr_scale)
    mu = cr.factor_shift(p, x)
    Lt, Wt = cr.simulate_tilted(p, x, TILT_N, seed=2, mu=mu)
    Lp = cr.simulate(p, TILT_N, seed=3)
    pi, si = cr.tail_probability(Lt, x, Wt)
    pp, sp = cr.tail_probability(Lp, x)
    hits = int((Lp > x + 1e-12).sum())
    vrf = pi * (1 - pi) / max(((Lt > x + 1e-12) * Wt).var(ddof=1), 1e-300)
    return dict(mu=mu, p_is=pi, se_is=si, p_plain=pp, se_plain=sp, hits=hits, vrf=vrf)


def render() -> None:
    common.header("Credit portfolio risk",
                  "The Gaussian one-factor model behind Basel IRB: a loan book's loss distribution, its "
                  "99.9% tail, and the losses seen once in ten thousand years.")

    with st.container(border=True):
        c0, c1, c2, c3, c4 = st.columns([1.6, 1, 1, 1, 1])
        preset = PRESETS[c0.selectbox("Loan book", list(PRESETS))]
        m = c1.slider("Loans", 50, 1500, preset["m"], step=50)
        spread = c2.slider("Size dispersion", 0.0, 2.0, preset["spread"], 0.1,
                           help="Log-normal spread of loan sizes: higher means a few large loans dominate.")
        lgd = c3.slider("Loss given default", 0.1, 0.9, preset["lgd"], 0.05)
        corr = c4.slider("Correlation × Basel", 0.5, 2.0, 1.0, 0.1,
                         help="Scales the Basel IRB asset correlations (12%-24%).")
        mix = preset["mix"]
        st.caption("Rating mix: " + ", ".join(f"{r} {s}%" for r, s in zip(RATINGS, mix) if s))

    with st.spinner(f"Simulating {PLAIN_N:,} years of defaults…"):
        r = plain(m, tuple(mix), spread, lgd, corr)

    st.subheader("Loss distribution over one year")
    cols = st.columns(5)
    cols[0].metric("expected loss", common.pct(r["el"]))
    cols[1].metric("VaR 99.9%", common.pct(r["var"]), help="The Basel IRB confidence level.")
    cols[2].metric("ES 99.9%", common.pct(r["es"]))
    cols[3].metric("IRB formula (granular)", common.pct(r["asrf"]),
                   help="Vasicek's limit of infinitely many small loans: the Basel IRB quantile.")
    cols[4].metric("concentration add-on", common.pct(r["var"] - r["asrf"]),
                   help="What the IRB formula misses because the book is not infinitely granular.")
    L = r["L"] * 100
    counts, edges = np.histogram(L, bins=120)
    h = pd.DataFrame({"loss": edges[:-1], "loss_end": edges[1:], "scenarios": counts, "floor": 0.8})
    h = h[h["scenarios"] > 0]
    base = alt.Chart(h).mark_bar(color="#8fa8c8").encode(
        x=alt.X("loss:Q", title="one-year loss, % of the book"), x2="loss_end:Q",
        y=alt.Y("scenarios:Q", scale=alt.Scale(type="log", domainMin=0.8), title="scenarios (log scale)"),
        y2="floor:Q")
    rules = pd.DataFrame({"x": [r["el"] * 100, r["var"] * 100, r["es"] * 100],
                          "label": ["expected loss", "VaR 99.9%", "ES 99.9%"]})
    rl = alt.Chart(rules).mark_rule(strokeDash=[5, 3], strokeWidth=2).encode(
        x="x:Q", color=alt.Color("label:N", scale=alt.Scale(domain=["expected loss", "VaR 99.9%", "ES 99.9%"],
                                                              range=[common.TEAL, common.GARNET, "#7a1f2b"]),
                                 legend=alt.Legend(orient="top", title=None)))
    st.altair_chart((base + rl).properties(height=300), use_container_width=True)
    common.note(f"{PLAIN_N:,} simulated years with the {'C++' if cr.HAS_CPP else 'NumPy'} engine. "
                f"Effective number of names {r['names']:.0f}; largest loan {common.pct(r['largest'], 1)} of the book.")

    st.subheader("Rare losses: importance sampling by exponential tilting")
    default_x = float(np.round(r["var"] * 1.45 * 100, 1))
    x = st.slider("Loss level to estimate the probability of (% of the book)", float(np.round(r["var"] * 100, 1)),
                  float(np.round(min(r["var"] * 3, 0.95) * 100, 1)), default_x, 0.1) / 100
    with st.spinner("Tilting the economy…"):
        q = rare(m, tuple(mix), spread, lgd, corr, x)
    a, b, c = st.columns(3)
    a.metric(f"plain Monte Carlo, {TILT_N:,} scenarios", f"{q['p_plain']:.1e}" if q["hits"] else "0 hits")
    a.caption(f"relative error ± {q['se_plain'] / q['p_plain']:.0%} ({q['hits']} scenarios got there)"
              if q["hits"] else "no scenario reached this loss")
    b.metric(f"importance sampling, {TILT_N:,} scenarios", f"{q['p_is']:.2e}")
    b.caption(f"relative error ± {q['se_is'] / q['p_is']:.1%}")
    c.metric("variance reduction", f"{q['vrf']:,.0f}×", help="How many plain scenarios one tilted scenario is worth.")
    st.markdown(
        f"How: first shift the economy into a recession (factor mean μ = {q['mu']:.2f}), then tilt every default "
        "probability exponentially, $q_i \\propto p_i e^{\\theta c_i}$, with θ set so that the tilted mean loss is "
        "exactly the target. Reweighting each scenario by its likelihood ratio removes the bias. This is Cramér's "
        "change of measure from large deviations (Glasserman and Li, 2005): the closest model, in relative entropy, "
        "under which the rare loss is typical.")

    with st.expander("Basel IRB capital by rating (LGD 45%, 99.9%, no maturity adjustment)"):
        pds = np.array(list(RATINGS.values()))
        rho = cr.basel_correlation(pds)
        st.dataframe(pd.DataFrame({"rating": list(RATINGS), "PD": [common.pct(v) for v in pds],
                                   "asset correlation": [common.pct(v, 1) for v in rho],
                                   "capital K per unit of exposure": [common.pct(v) for v in
                                                                      cr.irb_capital(pds, 0.45, rho)]}),
                     hide_index=True, use_container_width=True)
        st.markdown(f"Code: [`src/evaria/credit.py`]({common.REPO}/blob/main/src/evaria/credit.py), C++ core "
                    f"[`_credit.cpp`]({common.REPO}/blob/main/src/evaria/_credit.cpp) · report: "
                    f"[`results/credit/summary.md`]({common.REPO}/blob/main/results/credit/summary.md)")
