"""Shared pieces of the EVaRia web app: paths, data loaders, formatting and chart colours."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from evaria.backtest import DATA, FULL_HISTORY

ROOT = Path(__file__).resolve().parents[1]
ASSETS, RESULTS, RECORDS, SQL = ROOT / "assets", ROOT / "results", ROOT / "paper_trading", ROOT / "sql"
REPO = "https://github.com/zahi-glitch/kl-dro-spin-glass"

INK, GARNET, MIST, SLATE, TEAL, GOLD = "#1d2a44", "#c0395a", "#9aa4b1", "#5b6b85", "#2f7f86", "#c4932f"
STRATEGY_COLORS = {
    "Equal weight": MIST, "Markowitz": GOLD, "Minimum variance": TEAL, "Robust mean-variance": GARNET,
    "Benchmark: US stocks (SPY)": INK, "Benchmark: 60/40 stocks/bonds": SLATE,
}


def pct(v, digits=2) -> str:
    return "" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{100 * v:.{digits}f}%"


def header(title: str, subtitle: str) -> None:
    st.title(title)
    st.markdown(f"<p style='font-size:1.08rem;color:{SLATE};margin-top:-0.6rem'>{subtitle}</p>",
                unsafe_allow_html=True)


def note(text: str) -> None:
    st.caption(text)


@st.cache_data(show_spinner=False)
def load_json(rel: str) -> dict:
    return json.loads((RESULTS / rel).read_text())


@st.cache_data(show_spinner=False)
def stock_returns() -> pd.DataFrame:
    """Daily returns in % of the 10 bundled US stocks, 1990-2018."""
    prices = pd.read_csv(DATA, parse_dates=[0], index_col=0)[FULL_HISTORY].dropna()
    return 100 * prices.pct_change().iloc[1:]


def portfolio_losses(tickers) -> pd.Series:
    """Daily loss in % of an equal-weight portfolio of `tickers` (rebalanced daily)."""
    loss = -stock_returns()[list(tickers)].mean(axis=1)
    loss.name = "loss"
    return loss


def traffic_light(red_share: float, green_share: float) -> str:
    if red_share > 0:
        return "🔴 red zone reached"
    return "🟢 always green" if green_share >= 0.999 else "🟡 yellow at times"
