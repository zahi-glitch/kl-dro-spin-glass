# EVaRia

**Risk estimates with a measured margin for model error.**
Market risk, credit risk and portfolio construction, with exact worst-case computations, backtested on
1990–2018 data and monitored live.

[Dashboard](https://zahi-glitch.github.io/kl-dro-spin-glass/) ·
[Interactive app](https://kl-dro-spin-glass-cnf69lfxrvsd4wqpvzymvm.streamlit.app) ·
[Quickstart notebook](notebooks/risk_quickstart.ipynb)

---

## The problem, in one example

A risk manager estimates tomorrow's **value-at-risk (VaR)**: the loss that should be exceeded on only 1% of
days. The standard method, *historical simulation*, takes the last 250 trading days and reads off the
1% tail.

For an equal-weight portfolio of ten large US stocks at the end of 2007:

| | daily loss |
|---|---|
| worst day of 2007 | 3.60% |
| second-worst day | 3.37% |
| third-worst day | 3.15% |
| **historical VaR 99%** | **3.15%**, the third-worst day |

The estimate rests on two or three days of data. With one of them slightly different, the answer would be
different. **How much could the estimate be wrong, given that so little data supports it?** Standard risk
reports do not say.

## What EVaRia does

EVaRia answers that question, and turns the answer into a number.

1. **Start from the data.** Each of the last 250 days counts equally.
2. **Allow the data to be somewhat wrong.** Consider every reweighting of those days that is still
   statistically consistent with what was observed. A single budget, measured in *relative entropy*
   (Kullback–Leibler divergence), limits how far the weights may move.
3. **Report the worst case.** The worst reweighting always gives more weight to the bad days, in proportion
   to e<sup>loss/λ</sup>. EVaRia computes it **exactly**, in milliseconds.

For the example above, with a budget set to a 95% confidence level, the worst case is **3.60%** instead of
3.15%. The difference, 0.45 percentage points, is the **model-risk margin**: the part of the risk that comes
from having little data, not from the market.

This does not predict crises. In 2008 both numbers were exceeded many times (on 26 and 22 days), because
the market changed regime. EVaRia handles that separately, by rescaling the past to today's volatility; the
two corrections are compared in [section 1](#1-market-risk-how-wrong-can-a-var-estimate-be).

## What is in the repository

| question | answer in one line | details |
|---|---|---|
| **Market risk**: how wrong can a VaR estimate be? | Standard VaR was exceeded 94 times where 69 were expected (1991–2018); volatility filtering fixes the timing, the model-risk bound the level. | [section 1](#1-market-risk-how-wrong-can-a-var-estimate-be) |
| **Credit risk**: how bad can a bad year for a loan book be? | The Basel capital formula misses 0.36 percentage points of concentration risk in a 500-loan book; once-in-10,000-years losses are estimated about 2,400× more efficiently than by plain simulation. | [section 2](#2-credit-risk-how-bad-can-a-bad-year-be) |
| **Portfolios**: how much should past returns be trusted? | One parameter moves the portfolio from Markowitz to minimum variance; the robust portfolio has a Sharpe ratio of 1.00 against 0.94–0.95 over 26 years, computed more than 60× faster than with a generic solver. | [section 3](#3-portfolios-how-much-should-past-returns-be-trusted) |
| **Monitoring**: does it keep working on new data? | A scheduled job forecasts risk for a virtual $10,000 portfolio every trading day and records the outcome. | [section 4](#4-live-monitoring) |

---

## 1. Market risk: how wrong can a VaR estimate be?

Every day from 1991 to 2018, each method forecasts the next day's VaR 99% from the previous 250 days only. A
forecast is *exceeded* when the next day's loss is larger. Over 6,875 days, about 69 exceedances are expected.

| VaR 99% method | exceedances (69 expected) | in 2008 (about 2.5 expected) | do exceedances cluster? |
|---|---|---|---|
| historical simulation (the standard) | 94 | 16 | yes |
| historical + model-risk bound | 27 | 4 | yes |
| filtered by current volatility | 90 | 4 | much less, though still significant (p = 0.02) |
| filtered + model-risk bound | 25 | 1 | yes |

![VaR forecasts in 2007–2009](results/risk/crisis.png)

**How to read it**

- **The standard method underestimates risk and reacts late.** It moves in steps and lagged the 2008 crash:
  16 exceedances in that year alone.
- **Rescaling by current volatility fixes the timing** (16 → 4 exceedances in 2008), not the overall level.
- **The model-risk bound fixes the level.** At a 95% confidence budget it is too cautious (27 exceedances);
  at a tenth of that budget it gives the right rate (57–59 exceedances, statistically consistent with 69).
  With one year of data, the 1% tail is two or three observations, and the bound puts a number on that.
- **Limit:** no reweighting can create a loss larger than the worst one in the data.

The same approach gives Expected Shortfall (the average loss beyond VaR, required by Basel) and EVaR (the
worst average loss within the budget). Method: robust VaR solves a one-line equation, robust ES a
one-dimensional minimisation (`src/evaria/risk.py`), following Glasserman and Xu, *Robust risk measurement and
model risk* (2014). Full tables, including the tests used by regulators (Kupiec, Christoffersen, Basel traffic
light, Acerbi–Székely): [`results/risk/summary.md`](results/risk/summary.md).

## 2. Credit risk: how bad can a bad year be?

A loan book loses money when borrowers default, and defaults come in waves because borrowers share the same
economy. EVaRia uses the one-factor model behind the Basel capital rules: each borrower defaults when a common
economic factor and its own shock together fall below a threshold set by its default probability.

- **Check against Basel.** For 5,000 equal loans, the simulated capital matches the Basel formula across
  ratings (5.93% against 5.86% at a 1% default probability), as it should: the formula assumes many small loans.
- **What the formula misses.** For a 500-loan corporate book with unequal loan sizes, the simulated 99.9% loss
  is 5.94% of the book against 5.58% from the formula. The 0.36-point gap is concentration in a few large loans.
- **Losses seen once in 10,000 years.** Plain simulation almost never produces them. EVaRia simulates a model
  in which they are common (a recession, and higher default probabilities) and corrects for the change exactly
  (importance sampling, Glasserman and Li 2005). With 20,000 scenarios the error is 1–2%, against 64% for plain
  simulation: a variance reduction of about 2,400. The simulation core is written in C++.

![Relative error: plain simulation against importance sampling](results/credit/rare_events.png)

Full report: [`results/credit/summary.md`](results/credit/summary.md).

## 3. Portfolios: how much should past returns be trusted?

Markowitz portfolios trust past average returns fully, and react strongly to their noise. Minimum-variance
portfolios ignore them. EVaRia's robust portfolio minimises the worst-case risk over the same budget as above,
so the budget sets **how much past returns are trusted**: small budget, close to Markowitz; large budget,
close to minimum variance.

Walk-forward backtest, ten US stocks, 1992–2018: every month each strategy is re-estimated on the previous two
years only, long-only, with 0.1% trading costs. Settings were fixed before the results were seen.

| strategy | annual return | volatility | Sharpe ratio | largest fall | monthly turnover |
|---|---|---|---|---|---|
| Equal weight | 18.9% | 22.3% | 0.89 | −57.8% | 0.00 |
| Markowitz | 20.0% | 21.6% | 0.95 | −48.9% | 0.28 |
| Minimum variance | 15.6% | 16.9% | 0.94 | −38.5% | 0.07 |
| Robust (worst-case mean) | 17.5% | 17.9% | 0.99 | −38.8% | 0.16 |
| **Robust (worst-case mean and variance)** | 17.2% | 17.4% | **1.00** | −39.0% | 0.14 |

![Value of $1 and drawdown](results/backtest/equity.png)

**How to read it**

- **The robust portfolio behaves like minimum variance with a small tilt towards return.** Daily average
  returns are so noisy that, within a realistic budget, they carry little information.
- **The performance gain is small**: a Sharpe ratio of 1.00 against 0.94–0.95, on one dataset.
- **The clear gain is computational.** The worst case reduces to a minimisation over two numbers, computed
  exactly; the same portfolios take more than 60× longer with a generic solver (CVXPY with Clarabel), which
  also slows down sharply as the data window grows ([benchmark](results/backtest/speed_breakdown.md)).

Full tables, crisis periods and sensitivity to the budget: [`results/backtest/summary.md`](results/backtest/summary.md).

## 4. Live monitoring

A virtual $10,000 was invested at the close of 14 October 2026 in each strategy and in two benchmarks (US
stocks, and 60% stocks / 40% bonds), on nine funds, one per asset class. Every weekday after the US close a
scheduled GitHub Actions job:

- updates the value of each portfolio, without using any future data;
- forecasts each portfolio's next-day VaR, Expected Shortfall and model-risk bound, and stores it with the
  loss that follows, so the backtest extends day by day ([report](paper_trading/virtual_report.md));
- answers a set of questions in SQL on the stored records: performance, falls, behaviour on the market's
  bad days, concentration, risk exceedances ([analytics](paper_trading/analytics.md), queries in [`sql/`](sql)).

**What the first weeks show.** The robust portfolio holds about three quarters in one fund of medium-term US
government bonds. On 5 November it did not move while US stocks lost 4.4%; in the week to 13 November it lost
1.7% while stocks gained 2.6%, because bond prices fell. Low volatility is not low risk: the portfolio is a
concentrated bet on interest rates. The rules stay fixed during the live run. Seven weeks of data say nothing
about performance; they show that the monitoring works.

---

## Validation

| criterion | how it is checked |
|---|---|
| **Correct computation** | The worst cases are computed through an exact duality; the tests check them against direct solutions (agreement within 10⁻⁸), and the credit simulations against exact probabilities. |
| **No use of future data** | Every forecast and portfolio uses only data available on the day it is made; the tests check this. |
| **Performance on unseen data** | 28 years of daily risk forecasts with regulatory backtests; 26 years of monthly portfolio decisions with costs. |
| **Ongoing monitoring** | The daily job above. |
| **Limitations** | One dataset of ten well-known stocks (survivorship bias). No reweighting can exceed the worst observed loss. The portfolio gain over minimum variance is small. |
| **Tests** | 89 automated tests, including every page of the web app. |

## Try it

- **[Dashboard](https://zahi-glitch.github.io/kl-dro-spin-glass/)**: the main results and the live portfolio on
  one page, updated every trading day.
- **[Interactive app](https://kl-dro-spin-glass-cnf69lfxrvsd4wqpvzymvm.streamlit.app)**: choose a portfolio and
  the budget, build a loan book, move the trust in past returns. It sleeps after a few days without visitors;
  waking it takes about 30 seconds.
- **[Quickstart notebook](notebooks/risk_quickstart.ipynb)**: the market-risk computations step by step.

Locally:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[web,notebooks,test]"
streamlit run streamlit_app.py                 # the interactive app
jupyter lab notebooks/risk_quickstart.ipynb    # about 30 seconds
python scripts/risk_report.py                  # section 1, about 2 minutes
python scripts/credit_report.py                # section 2, about 5 minutes
python scripts/backtest.py                     # section 3, about 10 minutes
pytest                                         # the tests
```

The C++ part is compiled automatically when a C++ compiler is available (on a Mac: `xcode-select --install`);
otherwise the same model runs in NumPy.

## Repository layout

```
src/evaria/      risk.py                 VaR, Expected Shortfall, EVaR, model-risk bounds, backtests
                 credit.py, _credit.cpp  credit portfolio model, importance sampling, C++ core
                 dro.py, backtest.py     worst cases on data, robust portfolio, walk-forward backtest
                 live.py, analytics.py   live portfolio, risk monitor, records in SQLite
                 model.py, gibbs.py, dual.py, primal.py   the exact duality behind the worst cases
                 data/                   stock prices (PyPortfolioOpt test data, MIT licence)
streamlit_app.py, webapp/                the interactive app
scripts/         risk_report.py, credit_report.py, backtest.py, speed_breakdown.py   the reports
                 track.py, build_site.py the daily job and the dashboard
sql/             analytics queries on the live records
notebooks/       risk_quickstart.ipynb
results/         risk/, credit/, backtest/   reports and figures
paper_trading/   the live records
tests/
```

## Background: where the exact formulas come from

The worst case over a relative-entropy budget is a supremum over probability distributions, the same
mathematical object as a free energy in statistical mechanics. Kistler, Schmidt and Sebastiani (2023) showed
that, in a model from spin-glass theory, this supremum equals an infimum over a few numbers (a *Parisi-type
formula*), with one parameter acting as the price of the entropy budget. EVaRia applies that duality to data.
For the worst average loss (EVaR) the dual has one parameter; for the mean–variance risk of section 3, two.
That is why each worst case is exact and takes milliseconds.

*The name* comes from **EVaR**, the entropic value-at-risk: the worst average loss within a relative-entropy
budget of the data.

## Next steps

- **Cap each fund** (for example at 40%), so that low volatility cannot become a bet on a single asset.
- **Report risk contributions and interest-rate sensitivity**, not only volatility.
- **Choose the budget by validation** on past data, instead of fixing it.
- **Separate budgets for different levels of uncertainty.** The follow-up paper (Sebastiani and Schmidt, 2024)
  solves the problem with one budget per level of a hierarchy: for example, uncertainty about the economy and
  uncertainty about individual borrowers in credit risk. The test plan: set each budget from its own amount of
  data before looking at results, then compare with the single budget at equal average capital, using coverage
  tests and the Fissler–Ziegel score for VaR and Expected Shortfall together.

## Related projects

| repository | for whom | what |
|---|---|---|
| [Quantitative risk primer](https://github.com/zahi-glitch/quant-risk-primer) | anyone learning risk management | five notebooks on real data: returns, VaR and Expected Shortfall, backtesting, portfolios, credit risk, with exercises |
| [From spin glasses to DRO](https://github.com/zahi-glitch/spin-glass-tour) | the mathematically curious | an interactive tour from statistical mechanics to the worst case over a relative-entropy budget |

## Papers

- N. Kistler, M. A. Schmidt, G. Sebastiani, *On the REM approximation of TAP free energies*,
  J. Phys. A: Math. Theor. **56** (2023) 294001. [arXiv:2212.11718](https://arxiv.org/abs/2212.11718)
- G. Sebastiani, M. A. Schmidt, *On the GREM approximation of TAP free energies*,
  J. Phys. A: Math. Theor. **57** (2024) 335206. [arXiv:2401.13507](https://arxiv.org/abs/2401.13507)

Educational project; not investment advice.
