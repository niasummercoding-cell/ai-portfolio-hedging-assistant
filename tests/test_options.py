import pytest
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

#input test
import pytest

# Test 1: Invalid shares
@pytest.mark.parametrize("shares", [
    0,
    -100,
    1.5,
    True,
    float("inf"),
    float("nan")
])
def test_invalid_shares(shares):
    with pytest.raises((ValueError, TypeError)):
        protective_put_pnl(
            purchase_price=200,
            expiry_price=150,
            strike_price=180,
            premium_per_share=5,
            shares=shares
        )


# Test 2: Invalid purchase price
@pytest.mark.parametrize("purchase_price", [
    0,
    -200,
    float("inf"),
    float("nan")
])
def test_invalid_purchase_price(purchase_price):
    with pytest.raises(ValueError):
        protective_put_pnl(
            purchase_price=purchase_price,
            expiry_price=150,
            strike_price=180,
            premium_per_share=5,
            shares=100
        )
