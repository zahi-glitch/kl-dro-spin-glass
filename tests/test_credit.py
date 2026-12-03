"""Credit portfolio risk: simulation and importance sampling against exact results."""
import numpy as np
import pytest
from scipy import integrate
from scipy.stats import binom, norm

from tapdual import credit as cr

M, PD, RHO = 200, 0.01, 0.2
HOMOG = cr.homogeneous_portfolio(M, PD, RHO)
ENGINES = ["numpy"] + (["cpp"] if cr.HAS_CPP else [])


def exact_tail(x, m=M, pd=PD, rho=RHO):
    """P(L > x) for a homogeneous portfolio: a binomial tail integrated over the common factor."""
    k = int(np.floor(x * m))
    f = lambda z: binom.sf(k, m, norm.cdf((norm.ppf(pd) - np.sqrt(rho) * z) / np.sqrt(1 - rho))) * norm.pdf(z)  # noqa: E731
    return integrate.quad(f, -12, 12, points=[-6, -5, -4, -3, -2, 0], limit=1000, epsabs=1e-18, epsrel=1e-12)[0]


def test_basel_correlation_and_irb():
    assert cr.basel_correlation(1e-9) == pytest.approx(0.24, abs=1e-6)
    assert cr.basel_correlation(0.5) == pytest.approx(0.12, abs=1e-6)
    # by hand: PD 1% -> rho = 0.12 w + 0.24 (1 - w), w = 1 - e^{-0.5} = 0.393 -> rho = 0.193;
    # K = 0.45 [Phi((-2.326 + 0.439 * 3.090) / 0.898) - 0.01] = 0.45 (0.1405 - 0.01) = 0.0587
    assert cr.basel_correlation(0.01) == pytest.approx(0.1928, abs=5e-4)
    assert float(cr.irb_capital(0.01, 0.45, cr.basel_correlation(0.01))) == pytest.approx(0.0587, abs=5e-4)


def test_asrf_quantile_is_the_large_portfolio_limit():
    """With many small exposures, the simulated 99.9% loss quantile approaches Vasicek's formula."""
    big = cr.homogeneous_portfolio(5000, PD, RHO)
    L = cr.simulate(big, 40_000, seed=3, engine=ENGINES[-1])
    q = np.quantile(L, 0.999)
    assert q == pytest.approx(cr.asrf_quantile(big, 0.999), rel=0.08)
    assert np.mean(L) == pytest.approx(big.expected_loss(), rel=0.03)


@pytest.mark.parametrize("engine", ENGINES)
def test_plain_monte_carlo_matches_exact(engine):
    L = cr.simulate(HOMOG, 100_000, seed=5, engine=engine)
    est, se = cr.tail_probability(L, 0.0525)
    assert abs(est - exact_tail(0.0525)) < 4 * se


@pytest.mark.parametrize("engine", ENGINES)
@pytest.mark.parametrize("x", [0.0525, 0.1525, 0.3025])
def test_importance_sampling_is_unbiased_and_precise(engine, x):
    exact = exact_tail(x)
    L, W = cr.simulate_tilted(HOMOG, x, 20_000, seed=11, engine=engine)
    est, se = cr.tail_probability(L, x, W)
    assert abs(est - exact) < 4 * se
    assert se / exact < 0.03            # ~1-2% relative error from 20,000 samples, even at P = 2e-5


def test_lattice_losses_compare_exactly():
    """A sum of exposures equal to x can come out one rounding step above x: that must not count as L > x."""
    L = np.array([np.nextafter(0.15, 1.0), 0.0])
    assert L[0] > 0.15 and cr.tail_probability(L, 0.15)[0] == 0.0


def test_theta_solves_the_saddle_point_equation():
    P = cr.conditional_pd(HOMOG, np.array([-2.0, 0.0, 1.0]))
    c = HOMOG.exposure
    th = cr.tilt_theta(P, c, 0.2)
    q = cr._tilted(th, P, c)
    assert np.allclose(q @ c, 0.2, atol=1e-10) and (th > 0).all()
    assert cr.tilt_theta(P, c, 1e-6)[0] == 0.0                 # target below the mean: no tilt


@pytest.mark.skipif(not cr.HAS_CPP, reason="C++ engine not built")
def test_cpp_and_numpy_agree():
    p = cr.example_portfolio(300, seed=1)
    a = cr.simulate(p, 60_000, seed=1, engine="cpp")
    b = cr.simulate(p, 60_000, seed=2, engine="numpy")
    assert a.mean() == pytest.approx(b.mean(), rel=0.05) and a.mean() == pytest.approx(p.expected_loss(), rel=0.05)
    assert np.quantile(a, 0.99) == pytest.approx(np.quantile(b, 0.99), rel=0.1)
    x = float(np.quantile(a, 0.999))
    ea, sa = cr.tail_probability(*cr.simulate_tilted(p, x, 10_000, seed=3, engine="cpp")[:1], x,
                                 cr.simulate_tilted(p, x, 10_000, seed=3, engine="cpp")[1])
    eb, sb = cr.tail_probability(*cr.simulate_tilted(p, x, 10_000, seed=4, engine="numpy")[:1], x,
                                 cr.simulate_tilted(p, x, 10_000, seed=4, engine="numpy")[1])
    assert abs(ea - eb) < 4 * np.hypot(sa, sb)


def test_weighted_var_es():
    rng = np.random.default_rng(0)
    L = rng.standard_normal(200_000)
    v, e = cr.var_es(L, 0.99)
    assert v == pytest.approx(norm.ppf(0.99), abs=0.03)
    assert e == pytest.approx(norm.pdf(norm.ppf(0.99)) / 0.01, abs=0.04)
    # importance-sampled tail: draw from N(2.5, 1) and reweight to N(0, 1)
    Y = rng.standard_normal(200_000) + 2.5
    W = np.exp(-2.5 * Y + 2.5 ** 2 / 2)
    v2, e2 = cr.var_es(Y, 0.999, W)
    assert v2 == pytest.approx(norm.ppf(0.999), abs=0.02)
    assert e2 == pytest.approx(norm.pdf(norm.ppf(0.999)) / 0.001, abs=0.03)
