// C++ core of tapdual.credit: Monte Carlo of the Gaussian one-factor credit portfolio model.
//
//   simulate_losses(t, a, c, n, seed)            plain Monte Carlo: n portfolio losses
//   simulate_tilted(t, a, c, x, mu, n, seed)     importance sampling (Glasserman-Li): losses and
//                                                likelihood-ratio weights, aimed at the loss level x
//
// Obligor i defaults when a_i Z + b_i eps_i < t_i, with b_i = sqrt(1 - a_i^2); its loss is c_i.
// See credit.py for the mathematics; this file mirrors the NumPy reference implementation there.
#include <pybind11/numpy.h>
#include <pybind11/pybind11.h>

#include <cmath>
#include <random>
#include <stdexcept>
#include <utility>
#include <vector>

namespace py = pybind11;
using Array = py::array_t<double, py::array::c_style | py::array::forcecast>;

namespace {

inline double Phi(double x) { return 0.5 * std::erfc(-x / std::sqrt(2.0)); }

struct Book {
    std::vector<double> t, a, b, c;
    explicit Book(const Array& t_, const Array& a_, const Array& c_) {
        auto T = t_.unchecked<1>(), A = a_.unchecked<1>(), C = c_.unchecked<1>();
        const py::ssize_t m = T.shape(0);
        if (A.shape(0) != m || C.shape(0) != m) throw std::invalid_argument("t, a, c must have the same length");
        t.resize(m); a.resize(m); b.resize(m); c.resize(m);
        for (py::ssize_t i = 0; i < m; ++i) {
            t[i] = T(i); a[i] = A(i); c[i] = C(i);
            b[i] = std::sqrt(1.0 - a[i] * a[i]);
        }
    }
    std::size_t size() const { return t.size(); }
};

// Exponentially tilted default probability q_i(theta), stable for large theta * c_i.
inline double tilted(double p, double tc) { return p / (p + (1.0 - p) * std::exp(-tc)); }

// psi(theta) = sum_i log(1 + p_i (e^{theta c_i} - 1)), stable form.
double psi(const std::vector<double>& p, const std::vector<double>& c, double theta) {
    double s = 0.0;
    for (std::size_t i = 0; i < p.size(); ++i) {
        const double tc = theta * c[i];
        s += tc + std::log(p[i] + (1.0 - p[i]) * std::exp(-tc));
    }
    return s;
}

double tilted_mean(const std::vector<double>& p, const std::vector<double>& c, double theta) {
    double s = 0.0;
    for (std::size_t i = 0; i < p.size(); ++i) s += c[i] * tilted(p[i], theta * c[i]);
    return s;
}

// theta >= 0 with tilted mean loss = x: safeguarded Newton (psi'' > 0) with a bisection fallback.
double solve_theta(const std::vector<double>& p, const std::vector<double>& c, double x) {
    if (tilted_mean(p, c, 0.0) >= x) return 0.0;
    double lo = 0.0, hi = 1.0;
    while (tilted_mean(p, c, hi) < x) {
        hi *= 2.0;
        if (hi > 1e12) throw std::runtime_error("loss level x is not reachable");
    }
    double th = 0.5 * (lo + hi);
    for (int it = 0; it < 200; ++it) {
        double f = -x, df = 0.0;
        for (std::size_t i = 0; i < p.size(); ++i) {
            const double q = tilted(p[i], th * c[i]);
            f += c[i] * q;
            df += c[i] * c[i] * q * (1.0 - q);
        }
        if (f > 0) hi = th; else lo = th;
        double next = (df > 0) ? th - f / df : 0.5 * (lo + hi);
        if (!(next > lo && next < hi)) next = 0.5 * (lo + hi);      // Newton left the bracket: bisect
        if (std::abs(next - th) <= 1e-13 * (1.0 + th)) return next;
        th = next;
    }
    return th;
}

}  // namespace

py::array_t<double> simulate_losses(const Array& t, const Array& a, const Array& c, long n, unsigned long long seed) {
    const Book book(t, a, c);
    py::array_t<double> out(n);
    double* L = out.mutable_data();
    {
        py::gil_scoped_release release;
        std::mt19937_64 gen(seed);
        std::normal_distribution<double> N(0.0, 1.0);
        const std::size_t m = book.size();
        for (long s = 0; s < n; ++s) {
            const double Z = N(gen);
            double loss = 0.0;
            for (std::size_t i = 0; i < m; ++i)
                if (book.a[i] * Z + book.b[i] * N(gen) < book.t[i]) loss += book.c[i];
            L[s] = loss;
        }
    }
    return out;
}

py::tuple simulate_tilted(const Array& t, const Array& a, const Array& c, double x, double mu, long n,
                          unsigned long long seed) {
    const Book book(t, a, c);
    py::array_t<double> losses(n), weights(n);
    double* L = losses.mutable_data();
    double* W = weights.mutable_data();
    {
        py::gil_scoped_release release;
        std::mt19937_64 gen(seed);
        std::normal_distribution<double> N(0.0, 1.0);
        std::uniform_real_distribution<double> U(0.0, 1.0);
        const std::size_t m = book.size();
        std::vector<double> p(m);
        for (long s = 0; s < n; ++s) {
            const double Z = mu + N(gen);                               // 1. shifted factor
            for (std::size_t i = 0; i < m; ++i) p[i] = Phi((book.t[i] - book.a[i] * Z) / book.b[i]);
            const double th = solve_theta(p, book.c, x);                // 2. exponential tilt
            double loss = 0.0;
            for (std::size_t i = 0; i < m; ++i)
                if (U(gen) < tilted(p[i], th * book.c[i])) loss += book.c[i];
            L[s] = loss;
            W[s] = std::exp(-th * loss + psi(p, book.c, th) - mu * Z + 0.5 * mu * mu);
        }
    }
    return py::make_tuple(losses, weights);
}

PYBIND11_MODULE(_credit, m) {
    m.doc() = "C++ Monte Carlo core of tapdual.credit (Gaussian one-factor credit portfolio model)";
    m.def("simulate_losses", &simulate_losses, py::arg("t"), py::arg("a"), py::arg("c"), py::arg("n"),
          py::arg("seed") = 0, "Plain Monte Carlo: n portfolio losses.");
    m.def("simulate_tilted", &simulate_tilted, py::arg("t"), py::arg("a"), py::arg("c"), py::arg("x"),
          py::arg("mu"), py::arg("n"), py::arg("seed") = 0,
          "Importance sampling aimed at loss level x: (losses, likelihood-ratio weights).");
}
