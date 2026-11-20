
import pytest

from hedging.portfolio import StockHolding
from hedging.portfolio_analysis import calculate_portfolio_weights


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
