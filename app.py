
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd

from hedging.visualization import plot_portfolio_payoff
from hedging.portfolio import StockHolding
from hedging.portfolio_analysis import calculate_portfolio_weights, calculate_concentration_metrics
from hedging.scenario_analysis import simulate_portfolio_shock
from hedging.hedge_analysis import analyze_portfolio_hedge
from hedging.formatters import format_currency
from hedging.contracts import PutContract
from hedging.hedge_analysis import analyze_portfolio_contract_hedge

# 1. Page configuration
st.set_page_config(
    page_title="AI Portfolio Hedging Assistant",
    layout="wide"
)

# 2. Dashboard title
st.title("AI Portfolio Hedging Assistant")

st.write(
    "Explore portfolio risk and protective put strategies."
)

# Default hypothetical portfolio

default_portfolio = pd.DataFrame({
    "ticker": ["AMZN", "GOOGL", "NVDA", "AMD", "UBER"],
    "shares": [100, 50, 80, 40, 30],
    "purchase_price": [200.0, 180.0, 120.0, 100.0, 60.0],
    "current_price": [250.0, 200.0, 150.0, 100.0, 80.0]
})


st.subheader("Portfolio Holdings")

edited_df = st.data_editor(
    default_portfolio,
    hide_index=True,
    num_rows="dynamic",
    column_config={
        "shares": st.column_config.NumberColumn(
            "Shares",
            min_value=1,
            step=1
        ),
        "purchase_price": st.column_config.NumberColumn(
            "Purchase Price ($)",
            min_value=0.01
        ),
        "current_price": st.column_config.NumberColumn(
            "Current Price ($)",
            min_value=0.01
        )
    }
)

# Customer input validation
# Normalize ticker symbols
edited_df["ticker"] = (
    edited_df["ticker"]
    .astype("string")
    .str.strip()
    .str.upper()
)

# Check for empty portfolio
if edited_df.empty:
    st.warning("Please add at least one stock.")
    st.stop()

# Check for missing inputs
required_columns = [
    "ticker",
    "shares",
    "purchase_price",
    "current_price"
]

if edited_df[required_columns].isna().any().any():
    st.warning("Please complete all stock information.")
    st.stop()

if edited_df["ticker"].eq("").any():
    st.warning("Ticker symbols cannot be empty.")
    st.stop()

# Check for duplicate tickers
if edited_df["ticker"].duplicated().any():
    st.error("Duplicate ticker symbols are not allowed.")
    st.stop()

# Validate numeric columns
numeric_columns = [
    "shares",
    "purchase_price",
    "current_price"
]
# Convert input values to numbers
for col in numeric_columns:
    edited_df[col] = pd.to_numeric(
        edited_df[col],
        errors="coerce"
    )

# Reject missing or nonnumeric inputs
if edited_df[numeric_columns].isna().any().any():
    st.error("All numeric fields must contain valid numbers.")
    st.stop()

# Reject infinity
if not np.isfinite(
    edited_df[numeric_columns].to_numpy(dtype=float)
).all():
    st.error("Numeric values must be finite.")
    st.stop()

# Require positive whole-number shares
if (
    (edited_df["shares"] <= 0).any()
    or (edited_df["shares"] % 1 != 0).any()
):
    st.error("Shares must be positive whole numbers.")
    st.stop()

# Require positive stock prices
price_columns = ["purchase_price", "current_price"]

if (edited_df[price_columns] <= 0).any().any():
    st.error("Stock prices must be greater than zero.")
    st.stop()


## Convert customer input to class
holdings = []
current_prices = {}

for _, row in edited_df.iterrows():

    holding = StockHolding(
        ticker=row["ticker"],
        shares=int(row["shares"]),
        purchase_price=float(row["purchase_price"])
    )

    holdings.append(holding)

    current_prices[row["ticker"]] = float(
        row["current_price"]
    )


# 4. Reuse your existing calculation
portfolio_df = calculate_portfolio_weights(
    holdings,
    current_prices
)

# 6. Display portfolio metrics
total_value = portfolio_df["market_value"].sum()
pos_dict = calculate_concentration_metrics(portfolio_df)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Portfolio Value",
        format_currency(total_value)
    )

with col2:
    st.metric(
        "Largest Position",
        f"{pos_dict['largest_weight']:.2%}"
    )

with col3:
    st.metric(
        "Portfolio HHI",
        f"{pos_dict['hhi']:.3f}"
    )

# Interactive scenario-analysis section
st.subheader("Protective Put Scenario Analysis")

# Step 1: Select stock to hedge
hedged_ticker = st.selectbox(
    "Select stock to hedge",
    options=portfolio_df["ticker"].tolist()
)

# Step 2: Get the selected stock's current price
current_price = current_prices[hedged_ticker]

# Step 3: Create a dynamic expiration-price slider
expiry_price = st.slider(
    f"{hedged_ticker} price at expiration ($)",
    min_value=0.0,
    max_value=float(max(350, current_price * 2)),
    value=float(current_price),
    step=5.0
)

strike_price = st.number_input(
    "Put strike price ($)",
    min_value=1.0,
    value=230.0,
    step=5.0
)

premium_per_share = st.number_input(
    "Put premium per share ($)",
    min_value=0.0,
    value=8.0,
    step=1.0
)


# Get the selected stock's share quantity
hedged_row = portfolio_df.loc[
    portfolio_df["ticker"] == hedged_ticker
].iloc[0]

shares_owned = int(hedged_row["shares"])

# Maximum whole contracts without overhedging
max_contracts = (
    shares_owned // PutContract.CONTRACT_MULTIPLIER
)

if max_contracts == 0:
    st.info(
        "This holding has fewer than 100 shares. "
        "No standard put contract can be fully covered."
    )
    contract_count = 0
else:
    contract_count = st.number_input(
        "Number of put contracts",
        min_value=0,
        max_value=max_contracts,
        value=1,
        step=1
    )

# Calculate coverage
covered_shares = contract_count * 100
uncovered_shares = shares_owned - covered_shares

coverage_ratio = covered_shares / shares_owned

st.metric(
    "Put Coverage",
    f"{coverage_ratio:.2%}"
)

st.write(
    f"{covered_shares} shares covered, "
    f"{uncovered_shares} shares uncovered."
)


# TODO 1: Convert expiry_price to a percentage shock
shock = {hedged_ticker: expiry_price / current_prices[hedged_ticker] - 1}

# TODO 2: Run simulate_portfolio_shock()
# Keep Google's shock at -0.10
scenario_df = simulate_portfolio_shock(portfolio_df, shock)

# Create a PutContract object
put = PutContract(
    strike_price=strike_price,
    premium_per_share=premium_per_share,
    contracts=int(contract_count)
)

# Analyze the portfolio using actual contract quantities
analyzed_dict = analyze_portfolio_contract_hedge(
    scenario_df=scenario_df,
    hedged_ticker=hedged_ticker,
    put=put
)

hedging_benefit = (
    analyzed_dict["hedged_pnl"]
    - analyzed_dict["unhedged_pnl"]
)

# TODO 4: Display the two results using st.metric()
# - Unhedged Portfolio P&L
# - Hedged Portfolio P&L
# - Hedging benefit
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Unhedged Portfolio P&L",
        format_currency(
            analyzed_dict["unhedged_pnl"],
            show_sign=True
        )
    )
with col2:
    st.metric(
        "Hedged Portfolio P&L",
        format_currency(
            analyzed_dict["hedged_pnl"],
            show_sign=True
        )
    )

with col3:
    st.metric(
        label="Net Hedging Impact",
        value=format_currency(hedging_benefit,
                              show_sign=True)
    )


# interactive plot
st.subheader("Portfolio Hedging Payoff Chart")


# Generate a dynamic payoff-chart range
max_chart_price = max(
    350.0,
    current_price * 2,
    expiry_price * 1.2,
    strike_price * 1.25
)

expiry_prices = np.linspace(
    0,
    max_chart_price,
    101
)


# Generate the figure using our reusable function
fig = plot_portfolio_payoff(
    portfolio_df=portfolio_df,
    hedged_ticker=hedged_ticker,
    strike_price=strike_price,
    premium_per_share=premium_per_share,
    expiry_prices=expiry_prices,
    current_prices=current_prices,
    other_shocks={},
    selected_expiry_price=expiry_price,
    selected_result=analyzed_dict,
    put_contracts=int(contract_count)
)

# Display in Streamlit
st.pyplot(fig)

# Close the figure to avoid accumulating figures
plt.close(fig)

