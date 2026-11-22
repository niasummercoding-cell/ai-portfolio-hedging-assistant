
from hedging.hedge_analysis import compare_protective_put


def test_protective_put_when_stock_drops():
    result = compare_protective_put(
        current_price=250,
        expiry_price=175,
        shares=100,
        strike_price=230,
        premium_per_share=8
    )

    assert result["stock_pnl"] == -7500
    assert result["put_payoff"] == 5500
    assert result["premium_cost"] == 800
    assert result["hedged_pnl"] == -2800


def test_protective_put_when_stock_rises():
    result = compare_protective_put(
        current_price=250,
        expiry_price=280,
        shares=100,
        strike_price=230,
        premium_per_share=8
    )

    assert result['stock_pnl'] == 3000
    assert result['put_payoff'] == 0
    assert result['premium_cost'] == 800
    assert result['hedged_pnl'] == 2200
