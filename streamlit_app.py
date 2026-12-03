"""EVaRia web app: tail risk, credit risk and robust portfolios.

    pip install -e ".[web]"
    streamlit run streamlit_app.py
"""
import streamlit as st

from webapp import common, credit_risk, home, live, market_risk, portfolio

st.set_page_config(page_title="EVaRia: risk under the worst plausible tilt", page_icon=str(common.ASSETS / "evaria-mark.png"),
                   layout="wide")
st.logo(str(common.ASSETS / "evaria-logo.png"), icon_image=str(common.ASSETS / "evaria-mark.png"), link=common.REPO)

pages = [
    st.Page(home.render, title="Overview", icon="🛡️", url_path="overview", default=True),
    st.Page(market_risk.render, title="Market risk", icon="📉", url_path="market-risk"),
    st.Page(credit_risk.render, title="Credit risk", icon="🏦", url_path="credit-risk"),
    st.Page(portfolio.render, title="Robust portfolio", icon="⚖️", url_path="robust-portfolio"),
    st.Page(live.render, title="Live: virtual $10,000", icon="📈", url_path="live"),
]
st.navigation(pages).run()
