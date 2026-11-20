
from hedging.portfolio import StockHolding


def test_investment_cost():
    amazon = StockHolding("AMZN", 100, 200)
    assert amazon.investment_cost() == 20000


def test_market_value():
    amazon = StockHolding("AMZN", 100, 200)
    assert amazon.market_value(250) == 25000


def test_unrealized_pnl():
    amazon = StockHolding("AMZN", 100, 200)

    assert amazon.unrealized_pnl(150) == -5000
    assert amazon.unrealized_pnl(200) == 0
    assert amazon.unrealized_pnl(250) == 5000
