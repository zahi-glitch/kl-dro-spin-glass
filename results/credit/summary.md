# Credit portfolio risk report

Gaussian one-factor (Vasicek) model, the model behind the Basel IRB formula. Simulation engine: C++ (pybind11).

## 1. Check against the Basel IRB formula

Capital per unit of exposure (LGD 45%, corporate correlation, 99.9%, no maturity adjustment): the IRB formula against the unexpected loss (99.9% quantile minus expected loss) simulated for a portfolio of 5,000 equal loans (100,000 scenarios).

| PD | asset correlation | IRB capital K | simulated, 5,000 loans |
|---|---|---|---|
| 0.03% | 23.8% | 0.61% | 0.62% |
| 0.10% | 23.4% | 1.49% | 1.55% |
| 0.30% | 22.3% | 3.11% | 3.20% |
| 1.00% | 19.3% | 5.86% | 5.93% |
| 3.00% | 14.7% | 8.79% | 8.86% |
| 10.00% | 12.1% | 14.06% | 14.10% |

The formula is the limit of infinitely many small loans; 5,000 loans come close, which checks both the simulation and the formula.

## 2. A corporate loan book

500 loans rated from AA to CCC, unequal sizes (effective number of names 218, largest loan 1.7% of the book), LGD 45%, Basel correlations. 1,000,000 scenarios in 9.2 s.

| expected loss | VaR 99.9% | ES 99.9% | VaR 99.9%, infinitely granular (IRB) | concentration add-on |
|---|---|---|---|---|
| 0.67% | 5.94% | 7.15% | 5.58% | 0.36% |

The add-on is what the IRB formula misses because the book is not infinitely granular: a few large loans make the tail heavier.

## 3. Rare losses: importance sampling by exponential tilting

Probability of losing more than 8.66% of the book (about the 99.99% quantile). Reference from 400,000 tilted scenarios: P = 1.17e-04 ± 3.5e-07. Factor shift mu = -3.59 (a severe recession), then the default probabilities are tilted exponentially to make that loss typical (Glasserman and Li, 2005).

Relative error of the estimate (root mean square over 20 repetitions):

| scenarios | 1,000 | 2,000 | 5,000 | 10,000 | 20,000 | 50,000 |
|---|---|---|---|---|---|---|
| plain Monte Carlo | 195% | 156% | 89% | 85% | 64% | 34% |
| importance sampling | 5.0% | 3.2% | 2.0% | 1.9% | 1.4% | 1.0% |

Variance reduction factor: **2,442**: one tilted scenario is worth about 2,442 plain ones for this probability. The same weighted scenarios give VaR 99.99% = 8.87% and ES 99.99% = 10.26%. The plain estimate, 8.66%, rests on only about 100 of its 1,000,000 scenarios; since P(L > 8.66%) = 1.17e-04 is above 1e-4, the true quantile is indeed a little higher.

The tilt is Cramer's change of measure from large deviations: the model closest in relative entropy under which the rare loss is typical, the same Gibbs tilt as the KL worst case elsewhere in this repository.

## 4. C++ core against NumPy

Same model, same 500-loan book (`src/tapdual/_credit.cpp` against the vectorised NumPy reference in `credit.py`):

| task | C++ | NumPy | speed-up |
|---|---|---|---|
| 200,000 plain scenarios | 1.50 s | 1.82 s | 1.2x |
| 20,000 tilted scenarios (one saddle-point solve each) | 0.67 s | 14.12 s | 21.2x |

Plain simulation is mostly random-number generation, which NumPy already does in compiled code; the C++ core pays off in importance sampling, where every scenario needs its own saddle-point solve.

