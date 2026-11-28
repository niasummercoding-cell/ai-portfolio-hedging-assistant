
import pytest

from hedging.contracts import PutContract
from hedging.portfolio import StockHolding
from hedging.portfolio_analysis import calculate_portfolio_weights
from hedging.scenario_analysis import simulate_portfolio_shock
from hedging.hedge_analysis import analyze_portfolio_contract_hedge


def test_portfolio_partial_hedge():

    holdings = [
        StockHolding("AMZN", 150, 200),
        StockHolding("GOOGL", 50, 180)
    ]

    prices = {
        "AMZN": 250,
        "GOOGL": 200
    }

    portfolio_df = calculate_portfolio_weights(
        holdings, prices
    )

    scenario_df = simulate_portfolio_shock(
        portfolio_df,
        {"AMZN": -0.30, "GOOGL": -0.10}
    )

    put = PutContract(
        strike_price=230,
        premium_per_share=8,
        contracts=1
    )

    result = analyze_portfolio_contract_hedge(
        scenario_df=scenario_df,
        hedged_ticker="AMZN",
        put=put
    )

    assert result["unhedged_pnl"] == pytest.approx(-12250)
    assert result["hedged_pnl"] == pytest.approx(-7550)
    assert result["covered_shares"] == 100
    assert result["uncovered_shares"] == 50
    assert result["premium_cost"] == pytest.approx(800)
    assert result["put_payoff"] == pytest.approx(5500)



@pytest.mark.parametrize(
    "contracts, expected_pnl",
    [
        (0, -22500),
        (1, -17800),
        (2, -13100),
        (3, -8400)
    ]
)
def test_different_contract_quantities(
    contracts,
    expected_pnl
):
    holdings = [
        StockHolding("AMZN", 300, 200)
    ]

    prices = {"AMZN": 250}

    portfolio_df = calculate_portfolio_weights(
        holdings, prices
    )

    scenario_df = simulate_portfolio_shock(
        portfolio_df,
        {"AMZN": -0.30}
    )

    put = PutContract(
        strike_price=230,
        premium_per_share=8,
        contracts=contracts
    )

    result = analyze_portfolio_contract_hedge(
        scenario_df=scenario_df,
        hedged_ticker="AMZN",
        put=put
    )

    assert result["unhedged_pnl"] == pytest.approx(-22500)
    assert result["hedged_pnl"] == pytest.approx(expected_pnl)

    assert result["covered_shares"] == contracts * 100
    assert result["uncovered_shares"] == 300 - contracts * 100
