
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

    #Calculate stock P&L
    stock_pnl = expiry_price - purchase_price

    #Calculate put payoff
    put_payoff = max(strike_price - expiry_price, 0)

    #Calculate total premium cost
    total_pnl = (stock_pnl + put_payoff - premium_per_share) * shares

    #Return total P&L
    return total_pnl
