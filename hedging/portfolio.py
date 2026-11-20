
class StockHolding:
    def __init__(
        self,
        ticker: str,
        shares: int,
        purchase_price: float
    ):
        self.ticker = ticker
        self.shares = shares
        self.purchase_price = purchase_price

    def investment_cost(self) -> float:
        return self.shares * self.purchase_price

    def market_value(self, current_price: float) -> float:
        return self.shares * current_price

    def unrealized_pnl(self, current_price: float) -> float:
        return self.market_value(current_price) - self.investment_cost()
