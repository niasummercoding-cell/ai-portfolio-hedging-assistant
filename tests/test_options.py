
from hedging.options import protective_put_pnl

#stock fell
def test_stock_price_drops():
    result = protective_put_pnl(200, 150, 180, 5, 100)
    assert result == -2500

#stock unchanged
def test_stock_price_unchanged():
    result = protective_put_pnl(200, 200, 180, 5, 100)
    assert result == -500

#stock increased
def test_stock_price_increases():
    result = protective_put_pnl(200, 250, 180, 5, 100)
    assert result == 4500
