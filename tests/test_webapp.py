"""The web app: every page renders without errors (Streamlit's headless AppTest)."""
import pytest

pytest.importorskip("streamlit")
pytest.importorskip("altair")
from streamlit.testing.v1 import AppTest  # noqa: E402


def _home():
    from webapp import home
    home.render()


def _market_default():
    from webapp import market_risk
    market_risk.render()


def _credit():
    from webapp import credit_risk
    credit_risk.render()


def _portfolio():
    from webapp import portfolio
    portfolio.render()


def _live():
    from webapp import live
    live.render()


@pytest.mark.parametrize("page", [_home, _market_default, _credit, _portfolio, _live])
def test_page_renders(page):
    at = AppTest.from_function(page, default_timeout=180)
    at.run()
    assert not at.exception, at.exception
    assert at.title or at.markdown


def test_market_risk_custom_portfolio_is_computed():
    at = AppTest.from_function(_market_default, default_timeout=300)
    at.run()
    at.multiselect[0].set_value(["AAPL", "XOM", "JPM"])
    at.slider[0].set_value((2007, 2009))
    at.run()
    assert not at.exception, at.exception
    assert len(at.dataframe) == 1 and len(at.dataframe[0].value) == 4


def test_whole_app_navigation():
    at = AppTest.from_file("../streamlit_app.py", default_timeout=180)
    at.run()
    assert not at.exception, at.exception
