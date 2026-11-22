
import pytest
import pandas as pd

from hedging.portfolio import StockHolding
from hedging.portfolio_analysis import calculate_portfolio_weights
from hedging.portfolio_analysis import calculate_concentration_metrics


def test_portfolio_weights():
    holdings = [
        StockHolding("AMZN", 100, 200),
        StockHolding("GOOGL", 50, 180)
    ]

    prices = {
        "AMZN": 250,
        "GOOGL": 200
    }

    result = calculate_portfolio_weights(holdings, prices)

    assert result["market_value"].sum() == 35000
    assert result["portfolio_weight"].sum() == pytest.approx(1.0)


    weights = result.set_index("ticker")["portfolio_weight"]

    assert weights["AMZN"] == pytest.approx(25000 / 35000)
    assert weights["GOOGL"] == pytest.approx(10000 / 35000)


def test_empty_portfolio():
    with pytest.raises(ValueError):
        calculate_portfolio_weights([], {})


def test_concentration_metrics():
    df = pd.DataFrame({
        "portfolio_weight": [0.6, 0.3, 0.1]
    })

    result = calculate_concentration_metrics(df)

    assert result["largest_weight"] == pytest.approx(0.6)
    assert result["top_two_weight"] == pytest.approx(0.9)
    assert result["hhi"] == pytest.approx(0.46)

