
class PutContract:

    CONTRACT_MULTIPLIER = 100

    def __init__(
        self,
        strike_price: float,
        premium_per_share: float,
        contracts: int
    ):
        # TODO 1: Store the attributes
        self.strike_price = strike_price
        self.premium_per_share = premium_per_share
        self.contracts = contracts

    def covered_shares(self) -> int:
        # TODO 2: Calculate number of shares represented by the put contracts
        return self.contracts * PutContract.CONTRACT_MULTIPLIER

    def premium_cost(self) -> float:
        # TODO 3: Calculate total premium paid
        return self.premium_per_share * PutContract.CONTRACT_MULTIPLIER * self.contracts

    def payoff(self, expiry_price: float) -> float:
        # TODO 4: Calculate total put payoff at expiration
        return (max(self.strike_price - expiry_price, 0)
                * PutContract.CONTRACT_MULTIPLIER
                * self.contracts)
