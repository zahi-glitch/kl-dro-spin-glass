"""Credit portfolio risk: the Gaussian one-factor model, Basel IRB, and rare losses by exponential tilting.

Model (Vasicek / Gaussian copula, the model behind the Basel IRB formula)
-----------------------------------------------------------------------
Obligor i defaults when its asset value falls below a threshold:

    X_i = a_i Z + b_i eps_i < t_i,      a_i = sqrt(rho_i), b_i = sqrt(1 - rho_i), t_i = Phi^{-1}(PD_i),

with Z ~ N(0, 1) the common economic factor and eps_i ~ N(0, 1) idiosyncratic. The portfolio loss is
L = sum_i c_i 1{default_i}, with c_i = EAD_i LGD_i as a fraction of the total exposure. Given Z = z, defaults
are independent with probabilities p_i(z) = Phi((t_i - a_i z) / b_i): a bad economy (low z) raises them all.

Large portfolios (Vasicek's limit, Basel's ASRF model): L -> sum_i c_i p_i(Z), so the alpha-quantile of the
loss is sum_i c_i Phi((t_i + a_i Phi^{-1}(alpha)) / b_i), and the IRB capital per unit of exposure is
LGD [Phi((Phi^{-1}(PD) + sqrt(rho) Phi^{-1}(0.999)) / sqrt(1 - rho)) - PD] (before the maturity adjustment).
The difference between a simulated VaR and this formula is the effect of name concentration.

Rare losses: importance sampling (Glasserman and Li, Management Science 2005)
---------------------------------------------------------------------------
Plain Monte Carlo needs ~100/p samples to estimate a probability p with 10% relative error: hopeless deep in
the tail. Instead, simulate from a tilted model and reweight:
  1. shift the factor, Z ~ N(mu, 1) with mu < 0 (a worse economy), likelihood ratio exp(-mu Z + mu^2 / 2);
  2. given Z, tilt each default probability exponentially, q_i = p_i e^{theta c_i} / (1 + p_i (e^{theta c_i} - 1)),
     with theta chosen so that the tilted mean loss equals the target x (the saddle point of the conditional
     cumulant generating function psi(theta) = sum_i log(1 + p_i (e^{theta c_i} - 1))), likelihood ratio
     exp(-theta L + psi(theta)).
Step 2 is Cramer's exponential change of measure from large deviations, the same Gibbs tilt as the KL worst
case in dro.py: the tilted model is the closest one (in relative entropy) under which the loss x is typical.

Engines: a C++ core (tapdual._credit, built with pybind11 when a compiler is available) and a NumPy reference
implementation used as a fallback and to check it.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.stats import norm

try:
    from . import _credit as _cpp
except ImportError:                     # the C++ extension was not built: NumPy engine only
    _cpp = None

HAS_CPP = _cpp is not None


# --------------------------------------------------------------------------- portfolio
@dataclass
class Portfolio:
    pd: np.ndarray                # one-year probability of default
    lgd: np.ndarray               # loss given default
    ead: np.ndarray               # exposure at default
    rho: np.ndarray               # asset correlation with the common factor

    def __post_init__(self):
        n = max(np.size(v) for v in (self.pd, self.lgd, self.ead, self.rho))
        self.pd, self.lgd, self.ead, self.rho = (np.broadcast_to(np.asarray(v, dtype=float), (n,)).copy()
                                                 for v in (self.pd, self.lgd, self.ead, self.rho))

    @property
    def size(self) -> int:
        return self.pd.size

    @property
    def exposure(self) -> np.ndarray:
        """c_i = EAD_i LGD_i as a fraction of the total EAD: losses are in fractions of the portfolio."""
        return self.ead * self.lgd / self.ead.sum()

    @property
    def threshold(self) -> np.ndarray:
        return norm.ppf(self.pd)

    @property
    def loading(self) -> np.ndarray:
        return np.sqrt(self.rho)

    def expected_loss(self) -> float:
        return float(self.exposure @ self.pd)


def basel_correlation(pd) -> np.ndarray:
    """Basel IRB asset correlation for corporate exposures: from 24% (safest) down to 12% (riskiest)."""
    w = (1 - np.exp(-50 * np.asarray(pd, dtype=float))) / (1 - np.exp(-50))
    return 0.12 * w + 0.24 * (1 - w)


def example_portfolio(m: int = 500, seed: int = 0) -> Portfolio:
    """A corporate loan book: ratings from AA to CCC, unequal loan sizes (a few large names), LGD 45%."""
    rng = np.random.default_rng(seed)
    pds = np.array([0.0003, 0.001, 0.003, 0.01, 0.03, 0.10])       # roughly AA, A, BBB, BB, B, CCC
    share = np.array([0.10, 0.20, 0.30, 0.22, 0.13, 0.05])
    pd_ = rng.choice(pds, size=m, p=share)
    ead = rng.lognormal(0.0, 1.0, size=m)
    return Portfolio(pd=pd_, lgd=0.45, ead=ead, rho=basel_correlation(pd_))


def homogeneous_portfolio(m: int, pd: float, rho: float, lgd: float = 1.0) -> Portfolio:
    return Portfolio(pd=pd, lgd=lgd, ead=np.ones(m), rho=rho)


# --------------------------------------------------------------------------- Vasicek / Basel IRB
def asrf_quantile(p: Portfolio, alpha: float) -> float:
    """alpha-quantile of the loss in the infinitely granular limit (Basel's ASRF model)."""
    return float(p.exposure @ norm.cdf((p.threshold + p.loading * norm.ppf(alpha)) / np.sqrt(1 - p.rho)))


def irb_capital(pd, lgd, rho, alpha: float = 0.999) -> np.ndarray:
    """Basel IRB capital per unit of exposure, K = LGD (Vasicek quantile - PD), without maturity adjustment."""
    pd, rho = np.asarray(pd, dtype=float), np.asarray(rho, dtype=float)
    return lgd * (norm.cdf((norm.ppf(pd) + np.sqrt(rho) * norm.ppf(alpha)) / np.sqrt(1 - rho)) - pd)


# --------------------------------------------------------------------------- tilting (NumPy reference)
def conditional_pd(p: Portfolio, z) -> np.ndarray:
    """p_i(z) for each z (shape (k, m))."""
    z = np.atleast_1d(np.asarray(z, dtype=float))
    return norm.cdf((p.threshold[None, :] - p.loading[None, :] * z[:, None]) / np.sqrt(1 - p.rho)[None, :])


def _psi(theta, P, c):
    """Conditional cumulant generating function, stable for large theta * c. theta (k,), P (k, m)."""
    tc = theta[:, None] * c[None, :]
    return np.sum(tc + np.log(P + (1 - P) * np.exp(-tc)), axis=1)


def _tilted(theta, P, c):
    tc = theta[:, None] * c[None, :]
    return P / (P + (1 - P) * np.exp(-tc))


def tilt_theta(P, c, x, iters: int = 200) -> np.ndarray:
    """theta >= 0 with tilted mean loss sum_i c_i q_i(theta) = x (0 when the mean already exceeds x).

    psi'(theta) = sum_i c_i q_i(theta) is increasing, so bisection on [0, hi] is safe."""
    P = np.atleast_2d(P)
    k = P.shape[0]
    mean = P @ c
    lo, hi = np.zeros(k), np.ones(k)
    need = mean < x
    while True:
        short = need & (_tilted(hi, P, c) @ c < x)
        if not short.any():
            break
        hi[short] *= 2.0
        if hi.max() > 1e12:
            raise ValueError("loss level x is not reachable (larger than the total exposure)")
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        up = _tilted(mid, P, c) @ c < x
        lo = np.where(up, mid, lo)
        hi = np.where(up, hi, mid)
    return np.where(need, 0.5 * (lo + hi), 0.0)


def factor_shift(p: Portfolio, x: float) -> float:
    """Glasserman-Li mean shift: the z maximising log P(L > x | z) (Chernoff bound) - z^2 / 2."""
    c = p.exposure

    def neg(z):
        P = conditional_pd(p, z)
        th = tilt_theta(P, c, x)
        return -(_psi(th, P, c)[0] - th[0] * x - 0.5 * z * z)
    return float(minimize_scalar(neg, bounds=(-12.0, 0.0), method="bounded", options={"xatol": 1e-6}).x)


# --------------------------------------------------------------------------- simulation
def _numpy_plain(p: Portfolio, n, seed, chunk=4000):
    rng = np.random.default_rng(seed)
    c, t, a, b = p.exposure, p.threshold, p.loading, np.sqrt(1 - p.rho)
    out = np.empty(n)
    for s in range(0, n, chunk):
        k = min(chunk, n - s)
        Z = rng.standard_normal(k)
        X = a[None, :] * Z[:, None] + b[None, :] * rng.standard_normal((k, p.size))
        out[s:s + k] = (X < t[None, :]) @ c
    return out


def _numpy_is(p: Portfolio, x, mu, n, seed, chunk=2000):
    rng = np.random.default_rng(seed)
    c = p.exposure
    L, W = np.empty(n), np.empty(n)
    for s in range(0, n, chunk):
        k = min(chunk, n - s)
        Z = mu + rng.standard_normal(k)
        P = conditional_pd(p, Z)
        th = tilt_theta(P, c, x)
        Q = _tilted(th, P, c)
        loss = (rng.random((k, p.size)) < Q) @ c
        L[s:s + k] = loss
        W[s:s + k] = np.exp(-th * loss + _psi(th, P, c) - mu * Z + 0.5 * mu * mu)
    return L, W


def simulate(p: Portfolio, n: int, seed: int = 0, engine: str = "auto") -> np.ndarray:
    """n simulated portfolio losses (fractions of total exposure). engine: "auto", "cpp" or "numpy"."""
    if engine == "cpp" or (engine == "auto" and HAS_CPP):
        if not HAS_CPP:
            raise RuntimeError("the C++ engine is not built (pip install -e . with a C++ compiler and pybind11)")
        return _cpp.simulate_losses(p.threshold, p.loading, p.exposure, int(n), int(seed))
    return _numpy_plain(p, n, seed)


def simulate_tilted(p: Portfolio, x: float, n: int, seed: int = 0, mu: float | None = None,
                    engine: str = "auto"):
    """Importance sampling aimed at the loss level x: returns (losses, likelihood-ratio weights)."""
    mu = factor_shift(p, x) if mu is None else mu
    if engine == "cpp" or (engine == "auto" and HAS_CPP):
        if not HAS_CPP:
            raise RuntimeError("the C++ engine is not built")
        L, W = _cpp.simulate_tilted(p.threshold, p.loading, p.exposure, float(x), float(mu), int(n), int(seed))
        return np.asarray(L), np.asarray(W)
    return _numpy_is(p, x, mu, n, seed)


# --------------------------------------------------------------------------- estimators
def tail_probability(losses, x, weights=None) -> tuple:
    """Estimate of P(L > x) and its standard error (plain: weights None; importance sampling: weights).

    Losses are sums of exposures, so a loss of exactly x can come out as x + 1e-17 in floating point: the
    comparison allows for that, so that "L > x" means what it says."""
    hit = np.asarray(losses) > x + 1e-12
    w = hit.astype(float) if weights is None else hit * np.asarray(weights)
    return float(w.mean()), float(w.std(ddof=1) / np.sqrt(w.size))


def var_es(losses, alpha: float, weights=None) -> tuple:
    """VaR and expected shortfall at level alpha, from plain or weighted (importance-sampled) losses."""
    L = np.asarray(losses, dtype=float)
    w = np.ones_like(L) if weights is None else np.asarray(weights, dtype=float)
    order = np.argsort(L)[::-1]
    L, w = L[order], w[order] / L.size
    tail = np.cumsum(w)                                    # P(L >= L_j), from the largest loss down
    j = int(np.searchsorted(tail, 1 - alpha, side="right"))
    j = min(j, L.size - 1)
    var = L[j]
    above = L > var
    es = (np.sum(w[above] * L[above]) + var * (1 - alpha - w[above].sum())) / (1 - alpha)
    return float(var), float(es)
