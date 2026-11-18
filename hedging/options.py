import math

def purchase_price_validation(price: float) -> float:
    if price <= 0 or not math.isfinite(price):
        raise ValueError("Purchase price must be positive")

    return price

def expiry_price_validation(price: float) -> float:
    if price < 0 or not math.isfinite(price):
        raise ValueError("Expiry price must be non-negative")

    return price

def strike_price_validation(price: float) -> float:
    if price <= 0 or not math.isfinite(price):
        raise ValueError("Strike price must positive")

    return price

def premium_validation(premium_per_share: float) -> float:
    if premium_per_share < 0 or not math.isfinite(premium_per_share):
        raise ValueError("Premium per share must be non-negative")

    return premium_per_share

def shares_validation(shares: int) -> int:
    if type(shares) is not int or shares <= 0 or not math.isfinite(shares):
        raise ValueError("Shares price must be positive integer")

    return shares

def protective_put_pnl(
    purchase_price: float,
    expiry_price: float,
    strike_price: float,
    premium_per_share: float,
    shares: int
) -> float:
    """
    Calculate P&L for a stock position protected
    by put options at expiration.

    Assume one put covers each share and
    ignore transaction fees.
    """
    # Input validation check
    purchase_price_validation(purchase_price)
    expiry_price_validation(expiry_price)
    strike_price_validation(strike_price)
    premium_validation(premium_per_share)
    shares_validation(shares)

    #Calculate stock P&L
    stock_pnl = expiry_price - purchase_price

    #Calculate put payoff
    put_payoff = max(strike_price - expiry_price, 0)

    #Calculate total premium cost
    total_pnl = (stock_pnl + put_payoff - premium_per_share) * shares

    #Return total P&L
    return total_pnl
