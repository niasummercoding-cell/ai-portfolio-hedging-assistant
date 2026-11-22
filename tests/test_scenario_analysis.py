import pandas as pd
import pytest

from hedging.portfolio import StockHolding
from hedging.portfolio_analysis import calculate_portfolio_weights
from hedging.scenario_analysis import simulate_portfolio_shock

def test_multiple_stock_shocks():
    holdings = [
        StockHolding("AMZN", 100, 200),
        StockHolding("GOOGL", 50, 180)
    ]

    prices = {
        "AMZN": 250,
        "GOOGL": 200
    }

    portfolio_df = calculate_portfolio_weights(
        holdings, prices
    )

    result = simulate_portfolio_shock(
        portfolio_df,
        {"AMZN": -0.30, "GOOGL": 0.10}
    )

    assert result["pnl"].sum() == pytest.approx(-6500)

    assert result["expiry_market_value"].sum() == pytest.approx(
        28500
    )


@pytest.mark.parametrize("invalid_shock", [
    -1.5,
    float("nan"),
    float("inf"),
    True,
    "-0.30"
])
def test_invalid_shocks(invalid_shock):
    with pytest.raises(ValueError):
        simulate_portfolio_shock(
            portfolio_df=pd.DataFrame({
                "ticker": ["AMZN"],
                "shares": [100],
                "current_price": [250],
                "market_value": [25000]
            }),
            shocks={"AMZN": invalid_shock}
        )

