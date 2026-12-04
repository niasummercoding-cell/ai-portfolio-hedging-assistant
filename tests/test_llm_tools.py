import pytest

from hedging.portfolio import StockHolding
from hedging.portfolio_analysis import calculate_portfolio_weights
from hedging.llm_tools import simulate_hedge_scenario


def test_simulate_hedge_scenario():

    holdings = [
        StockHolding("AMZN", 150, 200),
        StockHolding("GOOGL", 50, 180)
    ]

    current_prices = {
        "AMZN": 250,
        "GOOGL": 200
    }

    portfolio_df = calculate_portfolio_weights(
        holdings, current_prices
    )

    result = simulate_hedge_scenario(
        portfolio_df=portfolio_df,
        hedged_ticker="AMZN",
        strike_price=230,
        premium_per_share=8,
        expiry_price=150,
        contracts=1,
        other_shocks={"GOOGL": -0.10}
    )

    assert result["unhedged_pnl"] == pytest.approx(-16000)
    assert result["hedged_pnl"] == pytest.approx(-8800)
    assert result["put_payoff"] == pytest.approx(8000)
    assert result["premium_cost"] == pytest.approx(800)
    assert result["covered_shares"] == 100
    assert result["uncovered_shares"] == 50