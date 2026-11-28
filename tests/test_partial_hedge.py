
import pytest
from hedging.contracts import PutContract
from hedging.hedge_analysis import analyze_partial_hedge


def test_partial_hedge():

    put = PutContract(
        strike_price=230,
        premium_per_share=8,
        contracts=1
    )

    result = analyze_partial_hedge(
        current_price=250,
        expiry_price=175,
        shares=150,
        put=put
    )

    assert result["stock_pnl"] == -11250
    assert result["covered_shares"] == 100
    assert result["uncovered_shares"] == 50
    assert result["put_payoff"] == 5500
    assert result["premium_cost"] == 800
    assert result["hedged_pnl"] == -6550



def test_overhedging_rejected():
    put = PutContract(
        strike_price=230,
        premium_per_share=8,
        contracts=2
    )

    with pytest.raises(ValueError):
        analyze_partial_hedge(
            current_price=250,
            expiry_price=175,
            shares=150,
            put=put
        )
