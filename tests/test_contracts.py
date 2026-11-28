
from hedging.contracts import PutContract


def test_put_contract():

    put = PutContract(
        strike_price=230,
        premium_per_share=8,
        contracts=1
    )

    assert put.covered_shares() == 100
    assert put.premium_cost() == 800

    # Stock price decreases to $175
    assert put.payoff(expiry_price=175) == 5500

    # Stock price increases to $280
    assert put.payoff(expiry_price=280) == 0
