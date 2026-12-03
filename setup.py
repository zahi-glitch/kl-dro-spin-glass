"""Build the optional C++ core of evaria.credit (everything else is configured in pyproject.toml).

If pybind11 or a C++ compiler is missing, the package installs without it and evaria.credit uses its
NumPy engine instead.
"""
from setuptools import setup

try:
    from pybind11.setup_helpers import Pybind11Extension
    ext_modules = [Pybind11Extension("evaria._credit", ["src/evaria/_credit.cpp"], cxx_std=17,
                                     extra_compile_args=["-O3"], optional=True)]
except ImportError:
    ext_modules = []

setup(ext_modules=ext_modules)
