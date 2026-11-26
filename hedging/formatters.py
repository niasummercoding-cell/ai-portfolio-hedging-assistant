
def format_currency(
    amount: float,
    show_sign: bool = False
) -> str:
    """Format a monetary amount in US dollars."""

    if show_sign:
        if amount > 0:
            return f"+${amount:,.2f}"
        elif amount < 0:
            return f"-${abs(amount):,.2f}"

    return f"${amount:,.2f}"
