<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/evaria-logo-dark.svg">
    <img src="assets/evaria-logo.svg" alt="EVaRia" width="420">
  </picture>
</p>

<p align="center"><b>How bad can it get, and how sure are you?</b><br>
Risk numbers with an honest margin for being wrong.</p>

<p align="center">
  <a href="https://zahi-glitch.github.io/kl-dro-spin-glass/">Dashboard</a> ·
  <a href="https://kl-dro-spin-glass-cnf69lfxrvsd4wqpvzymvm.streamlit.app">Interactive app</a> ·
  <a href="notebooks/risk_quickstart.ipynb">Quickstart notebook</a> ·
  <a href="#market-risk-with-model-risk">Results</a>
</p>

Every risk number is estimated from the past, and the past is short: a year of data holds only two or three
truly bad days. EVaRia asks a sharper question than "how bad was the worst 1% of days?": **among all the
worlds the data cannot rule out, which one hurts most?** It answers with one idea from large-deviation theory,
tilting the past towards its bad days as far as the evidence allows, and computes the answer exactly.

| if you… | EVaRia gives you |
|---|---|
| **set loss limits** (market risk) | tomorrow's value-at-risk and Expected Shortfall, plus a *model-risk margin*: how much higher they could be, given how little data there is |
| **run a loan book** (credit risk) | the loss distribution, the Basel capital and what it misses, and the odds of a once-in-10,000-years loss, about 2,400× more efficiently than plain simulation |
| **build a portfolio** | one dial for how much to trust past returns, from "chase the averages" (Markowitz) to "ignore them" (minimum variance) |
| **need proof it works** | 28 years of backtests with the tests regulators use, and a robot that runs it on a virtual $10,000 every trading day |

**Why trust it?**
- **No peeking at the future:** every forecast is made only with data available on that day.
- **Honest results:** the weak points are reported too; for example, the robust portfolio beats simpler ones
  only modestly.
- **Checked:** 89 automated tests, with the key formulas compared against exact answers.

*The name:* **EVaR**, the entropic value-at-risk, is the worst average loss within a relative-entropy budget of
the data; the same exponential tilt runs through everything here.

> **For risk practitioners**
>
> - **Market risk**: daily VaR and Expected Shortfall (historical and volatility-filtered), EVaR, and
>   **model-risk versions**, the worst VaR / ES within a KL ball of the data: how wrong the estimate could be
>   given a one-year window. Exact, not simulated. Backtested over 1991–2018 with Kupiec, Christoffersen, the
>   Basel traffic light and Acerbi–Székely: historical VaR 99% is exceeded 94 times where 69 were expected,
>   16 times in 2008 alone; volatility filtering fixes the timing, the model-risk bound fixes the level.
> - **Credit risk**: the Gaussian one-factor (Vasicek) model behind Basel IRB, checked against the IRB
>   formula; VaR / ES of a 500-loan book with its concentration add-on; rare losses by importance sampling
>   (exponential tilting), about 2,400× less variance than plain Monte Carlo at the 99.99% level; C++ core.
> - **Portfolios**: a KL-robust portfolio with Sharpe ratio 1.00 vs 0.94–0.95 for Markowitz and minimum
>   variance over 26 years; with the exact dual, more than 60× faster than a generic conic solver
>   ([benchmark](results/backtest/speed_breakdown.md)).
> - **Live**: a virtual $10,000 tracked by a GitHub Actions robot, with a daily risk monitor (next-day VaR
>   and ES, exceptions counted as they happen) and SQL analytics on its records.

## The product

- **Dashboard** (GitHub Pages, refreshed by the robot after every trading day): the headline results, the
  live virtual portfolio and the risk monitor on one fast page. Built by `scripts/build_site.py`.
- **[Interactive app](https://kl-dro-spin-glass-cnf69lfxrvsd4wqpvzymvm.streamlit.app)** (Streamlit, `streamlit_app.py`): five pages to explore the models yourself.
  It sleeps after a few days without visitors; waking it takes about 30 seconds.
  - *Market risk*: pick a portfolio and years, set how much to distrust the data, see next-day risk, daily
    forecasts and the backtests.
  - *Credit risk*: build a loan book, see its loss distribution against the IRB formula, and estimate a
    once-in-10,000-years loss with and without importance sampling.
  - *Robust portfolio*: move the KL budget between Markowitz and minimum variance, and see which days the
    adversary upweights.
  - *Live*: the virtual $10,000, the risk monitor, and every SQL query with its result.
- **Python package** `evaria` and a **quickstart notebook**, for those who want the code.
- **Two companion projects**: a [primer on quantitative risk](https://github.com/zahi-glitch/quant-risk-primer) and an [interactive tour from spin glasses to DRO](https://github.com/zahi-glitch/spin-glass-tour) (see [Related projects](#related-projects)).

| module | what it is | results | code |
|---|---|---|---|
| Market risk | VaR, ES, EVaR with model-risk bounds; filtered historical simulation; regulatory backtests | [`results/risk/`](results/risk/summary.md) | `risk.py` |
| Credit risk | Vasicek / Basel IRB model, credit VaR and ES, importance sampling, C++ core | [`results/credit/`](results/credit/summary.md) | `credit.py`, `_credit.cpp` |
| Robust portfolio | KL-robust portfolios, walk-forward backtest, speed against a conic solver | [`results/backtest/`](results/backtest/summary.md) | `dro.py`, `backtest.py` |
| Live and SQL | virtual portfolio, daily risk monitor, SQL analytics on the records | [`paper_trading/`](paper_trading/analytics.md) | `live.py`, `analytics.py`, `sql/` |
| Theory | the sup–inf duality behind the exact worst cases | tests | `model.py`, `gibbs.py`, `dual.py`, `primal.py` |

89 automated tests check the duality, the risk and credit models against exact results, the SQL against
pandas, and that every page of the web app renders.

## Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[web,notebooks,test]"
streamlit run streamlit_app.py                 # the interactive app
jupyter lab notebooks/risk_quickstart.ipynb    # risk measures and backtests, about 30 seconds
python scripts/risk_report.py                  # the full 28-year risk report, about 2 minutes
python scripts/credit_report.py                # credit portfolio risk, about 5 minutes
pytest                                         # the checks
```

The C++ core of the credit module is built automatically when a C++ compiler is available (on a Mac:
`xcode-select --install`); otherwise the same model runs in NumPy.

## Risk measurement with model risk

The worst-case mean over a ball of radius log(1/(1−α)) is the **entropic
value-at-risk** (EVaR), an upper bound on Expected Shortfall; and the worst VaR or ES over a small ball around
the data is a **model-risk** version of the standard measures (as in Glasserman and Xu, *Robust risk
measurement and model risk*, Quantitative Finance 2014). Both are computed exactly: robust VaR by a Bernoulli
equation, robust ES by a minimax swap and the same one-dimensional dual (`src/evaria/risk.py`).

Daily forecasts for the equal-weight portfolio, 1990–2018, each from the previous 250 days, backtested
with the tests risk teams use (Kupiec, Christoffersen, Basel traffic light, Acerbi–Székely for ES):

| VaR 99% method | exceptions (target 69) | in 2008 | clustering | ES 97.5%: Z2 (0 = right) |
|---|---|---|---|---|
| historical simulation | 94 | 16 | rejected | 0.29 |
| historical + robust (KL) | 27 | 4 | rejected | −0.43 |
| filtered by EWMA volatility | 90 | 4 | borderline (p = 0.02) | 0.12 |
| filtered + robust (KL) | 25 | 1 | rejected | −0.46 |

![crisis](results/risk/crisis.png)

How to read it:

- **Historical simulation underestimates risk and reacts late**: a staircase that lagged the 2008 crash,
  with 16 exceptions that year instead of about 2.5.
- **Volatility filtering fixes the timing** (16 → 4 exceptions in 2008, no 250-day window in the Basel red
  zone), not the level.
- **The KL-robust adjustment fixes the level, and shows how little one year of data says about the tail.**
  With 250 days, VaR 99% is the third-worst day of the year; at a 95% confidence radius the model-risk bound
  is the worst day, which is too conservative (27 exceptions). A tenth of that radius (the second-worst day)
  gives the right rate (57–59 exceptions, Kupiec test passed).
- **Limit**: no distribution in the ball can put weight beyond the worst loss in the window; historical
  methods cannot imagine a crash worse than the ones they have seen.

Full tables and the sensitivity in ρ: [`results/risk/summary.md`](results/risk/summary.md). Reproduce with
`python scripts/risk_report.py` (about 2 minutes).

## Credit portfolio risk: Basel IRB and rare losses

Obligor *i* defaults when its asset value √ρᵢ Z + √(1−ρᵢ) εᵢ falls below Φ⁻¹(PDᵢ), with Z the common
economic factor: the Gaussian one-factor model behind the Basel IRB formula (`src/evaria/credit.py`).

- **Check against Basel IRB.** For portfolios of 5,000 equal loans the simulated 99.9% unexpected loss matches
  the IRB capital formula across ratings (PD 1%: 5.93% simulated vs 5.86% formula), as it should: the formula
  is the limit of infinitely many small loans.
- **A 500-loan corporate book** (AA to CCC, unequal sizes): expected loss 0.67%, VaR 99.9% 5.94%,
  ES 99.9% 7.15%. The IRB formula gives 5.58%: the 0.36% gap is the name-concentration add-on it misses.
- **Rare losses by exponential tilting** (Glasserman and Li, 2005). To estimate the probability of a loss
  seen once in 10,000 years, shift the economy into a recession and tilt each default probability so that
  the loss becomes typical, then reweight by the likelihood ratio. This is Cramér's change of measure from
  large deviations, the same Gibbs tilt as the KL worst case above. Result: 1–2% relative error from 20,000
  scenarios where plain Monte Carlo is still off by 64%, a variance reduction of about 2,400. Tested against
  the exact tail probability of a homogeneous portfolio.
- **C++ core** (`src/evaria/_credit.cpp`, pybind11): 21× faster than the vectorised NumPy reference for the
  tilted simulation, where every scenario solves its own saddle-point equation.

![rare events](results/credit/rare_events.png)

Full report: [`results/credit/summary.md`](results/credit/summary.md).

## Case study: KL-robust portfolios on 28 years of US stocks

Walk-forward backtest on daily prices of 10 US stocks (1990–2018, including the dot-com crash and 2008):
every month each strategy is re-estimated on the last two years, long-only, with 10 bps costs. Settings
were fixed before looking at the results.

**The Parisi-type dual makes the robust portfolio more than 60× faster to compute.** On the last 24 monthly
rebalances, the robust mean–variance backtest took 1.1 s with the dual and 69 s with a generic conic solver
(CVXPY + Clarabel), with the same portfolios (weights differ by at most 2·10⁻⁴); repeated runs give 61–83×.
One worst case costs 2–6 ms whatever the window, while the conic solver slows from 7 ms to 1.2 s as the
window grows from six months to 16 years, and occasionally fails to converge (`results/backtest/summary.md`).
The end-to-end gain is larger than the per-call gain on random 504-day windows (10×) for two measured reasons:
on the backtest's own problems each conic solve took about 53× longer than the dual, and the optimiser needed
1.65× more of them ([breakdown](results/backtest/speed_breakdown.md), `scripts/speed_breakdown.py`).

![speed](results/backtest/speed.png)

| strategy | annual return | volatility | Sharpe | max drawdown | turnover |
|---|---|---|---|---|---|
| Equal weight | 18.9% | 22.3% | 0.89 | −57.8% | 0.00 |
| Markowitz (mean − γ·variance) | 20.0% | 21.6% | 0.95 | −48.9% | 0.28 |
| Minimum variance | 15.6% | 16.9% | 0.94 | −38.5% | 0.07 |
| Robust mean (KL ball = EVaR) | 17.5% | 17.9% | 0.99 | −38.8% | 0.16 |
| **Robust mean–variance (KSS23 dual)** | 17.2% | 17.4% | 1.00 | −39.0% | 0.14 |

![wealth and drawdown](results/backtest/equity.png)

How to read it:

- **At the default budget, robust ≈ minimum variance.** Within a budget ρ the adversary can lower each
  asset's average daily return by about √(2ρ) standard deviations (0.3σ at ρ = 0.05 per day), far more
  than any real daily average. The averages then carry almost no information: the robust portfolio is
  minimum variance with a small tilt towards return.
- **ρ is a knob between Markowitz and minimum variance**: choosing it is choosing how much to trust past
  average returns. Along the whole range the Sharpe ratio stays at 0.98–1.00, a little above both ends:
  a modest gain, on one dataset. ([chart](results/backtest/sensitivity.png))
- **Exact and fast.** The worst case is an inf over two numbers instead of a sup over 504 day-weights; the
  portfolio gradient is read off the worst-case weights (Danskin's theorem).
- **Limits.** No clear performance edge over minimum variance; the mean–variance version performs like the
  linear one (EVaR), so its edge here is computational. Survivorship bias (well-known companies chosen
  today), zero risk-free rate, one dataset.

Full tables, crises and sensitivities: [`results/backtest/summary.md`](results/backtest/summary.md).
Reproduce with `pip install -e ".[backtest]"` and `python scripts/backtest.py` (about 10 minutes).
Data: [PyPortfolioOpt test prices](src/evaria/data/README.md), MIT licence.

## Live tracking

A virtual $10,000 was invested at the close of 14 October 2026 in each strategy and in two benchmarks
(US stocks, 60/40 stocks/bonds), on nine ETFs, one per asset class. The workflow
`.github/workflows/paper-trading.yml` runs `scripts/track.py` every weekday after the US close. It keeps
the records in `paper_trading/` as CSV files in long format (values, holdings and fund prices at each
close, and the risk forecasts), updates the report, and once a month logs the portfolios to `log.csv`. A
weekly report is posted as an Issue. Educational, no real money, not investment advice.

- **Risk monitor** ([`virtual_report.md`](paper_trading/virtual_report.md)): every evening, each portfolio's
  VaR 99%, Expected Shortfall 97.5% and model-risk ES for the next trading day, from its current holdings and
  the last 250 days (filtered historical simulation), and how often the VaR has been exceeded since the start.
  Every forecast is stored with the loss that followed (`risk_forecasts.csv`), so the backtest builds up live.
- **SQL analytics** ([`analytics.md`](paper_trading/analytics.md)): `src/evaria/analytics.py` loads the
  records into SQLite and the queries in [`sql/`](sql) answer one question each, with window functions for
  returns, running peaks and month ends: performance and drawdowns, behaviour on the market's up and down days,
  monthly returns, concentration (effective number of holdings), the funds that moved, and the risk exceptions.
  Each query is tested against the same computation in pandas.

```sql
-- sql/vs_market.sql (excerpt): how much of the market's average fall does each portfolio take on?
SELECT d.strategy,
       100.0 * AVG(CASE WHEN m.mkt < 0 THEN d.ret END) / AVG(CASE WHEN m.mkt < 0 THEN m.mkt END) AS downside_capture_pct
FROM daily AS d JOIN market AS m USING (date)
GROUP BY d.strategy;
```

In its first seven weeks, the robust portfolio took on almost none of the market's average fall on down days
(about 1–2%, against 54–55% for the 60/40 benchmark), and almost none of its rises either: it barely moved
with stocks.

**What the first weeks show.** Like minimum variance, the robust portfolio holds about three quarters in
one fund of medium-term US government bonds (IEF). In the stock sell-off of 5 November it did not move
while US stocks lost 4.4%; in the week to 13 November it lost 1.7% while stocks gained 2.6%, because bond
prices fell as interest rates rose. Low *volatility* is not low *risk*: the portfolio is a concentrated bet
on interest rates. The rules stay fixed during the live run (changing them after a bad week is what the
tracking is meant to prevent); possible improvements are listed below.

## Next steps

- **Cap each fund** (for example at 40%) so that low volatility cannot turn into a bet on a single asset.
- **Measure concentration, not only volatility**: the effective number of holdings is now reported; add each
  fund's risk contribution and the sensitivity to interest rates.
- **Broaden the safe assets**: inflation-linked bonds (TIP) or short-term Treasuries, so that "safe" does
  not mean "exposed to rising rates".
- **Choose ρ by validation** instead of fixing it: ρ is how much to distrust past returns, and the backtest
  shows it moves the portfolio from Markowitz to minimum variance.
- **Hierarchical model risk (GREM-type duals)**: the sequel paper (Sebastiani and Schmidt, 2024) solves the
  same problem with *nested* relative-entropy budgets, one per level of a hierarchy, and a Parisi-type dual with
  ordered parameters m₁ ≤ … ≤ mₙ. Applied here: separate distrust budgets for the economy and for individual
  borrowers in credit, or for volatility regimes and for days within them in market risk. Whether it helps is an
  empirical question; the test plan is to calibrate each level's budget from its own sample size before looking
  at results, then compare against the single budget at equal average capital (coverage tests and the
  Fissler–Ziegel score for VaR and ES jointly) and, for credit, in a simulation study where the true model is known.
- **Machine-learning return forecasts** as inputs, with the robust portfolio deciding how much to trust
  them: developed in a separate capstone project.

## Why it is exact and fast: the statistical-mechanics connection

A worst case over a KL ball is a **sup** over probability measures, like a free energy in statistical
mechanics; the Parisi formula of spin-glass theory is an **inf**. In REM-type approximations of TAP free
energies ([KSS23](https://doi.org/10.1088/1751-8121/acdf30)) the two are Lagrange duals, and the Parisi parameter m is the price of an entropy budget. That is exactly how KL-robust
optimisation prices distrust in data: an adversary may reweight the data within a relative-entropy budget
ρ, and the worst case is a Gibbs measure. For a non-linear risk such as mean–variance, the worst case is
the inf over two numbers (q, m) of the Parisi-type formula.

In practice this turns a worst case over hundreds of day-weights into a minimisation over one or two
numbers: exact (primal and dual agree to about 10⁻⁸ in the tests) and a few milliseconds per evaluation.

## Related projects

EVaRia is the product; two companion repositories cover the background:

| repository | for whom | what |
|---|---|---|
| [**Quantitative risk primer**](https://github.com/zahi-glitch/quant-risk-primer) | anyone learning risk management | five notebooks on real data: returns and fat tails, VaR / ES / EVaR and model risk, backtesting, portfolios, credit risk, with exercises |
| [**From spin glasses to DRO**](https://github.com/zahi-glitch/spin-glass-tour) | the mathematically curious | an interactive desktop tour from statistical mechanics, spin glasses and Hopfield networks to the worst case over a KL ball, where the exact formulas used here come from |

## Repository layout

```
src/evaria/             risk.py                      VaR, ES, EVaR, model-risk versions, backtests
                        credit.py, _credit.cpp       credit portfolio model, importance sampling, C++ core
                        dro.py, backtest.py          KL-robust worst cases, robust portfolio, case study
                        live.py, analytics.py        live tracking, risk monitor, records in SQLite
                        model.py, gibbs.py, dual.py, primal.py   the sup-inf duality behind the exact worst cases
                        data/                        stock prices (PyPortfolioOpt, MIT)
streamlit_app.py, webapp/                            the interactive app
scripts/                risk_report.py, credit_report.py, backtest.py, speed_breakdown.py   reports
                        track.py, build_site.py      the daily robot and the dashboard
sql/                    analytics queries on the paper-trading records
notebooks/              risk_quickstart.ipynb
results/                risk/, credit/, backtest/    reports, figures, data behind the dashboard
paper_trading/          the robot's records
assets/                 logo (make_logo.py draws it)
tests/
```

## Papers

- N. Kistler, M. A. Schmidt, G. Sebastiani, *On the REM approximation of TAP free energies*,
  J. Phys. A: Math. Theor. **56** (2023) 294001. [arXiv:2212.11718](https://arxiv.org/abs/2212.11718)
- G. Sebastiani, M. A. Schmidt, *On the GREM approximation of TAP free energies*,
  J. Phys. A: Math. Theor. **57** (2024) 335206. [arXiv:2401.13507](https://arxiv.org/abs/2401.13507)
