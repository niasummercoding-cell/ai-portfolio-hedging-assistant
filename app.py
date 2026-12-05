
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import json

from openai import OpenAIError
from hedging.llm_assistant import explain_portfolio_with_tools
from hedging.visualization import plot_portfolio_payoff
from hedging.portfolio import StockHolding
from hedging.portfolio_analysis import calculate_portfolio_weights, calculate_concentration_metrics
from hedging.scenario_analysis import simulate_portfolio_shock
from hedging.hedge_analysis import analyze_portfolio_hedge
from hedging.formatters import format_currency
from hedging.contracts import PutContract
from hedging.hedge_analysis import analyze_portfolio_contract_hedge
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from hedging.market_data import (
    get_latest_price,
    get_option_expirations,
    get_put_chain
)

@st.cache_data(ttl=300)
def cached_latest_price(ticker):
    return get_latest_price(ticker)


@st.cache_data(ttl=300)
def cached_expirations(ticker):
    return get_option_expirations(ticker)


@st.cache_data(ttl=300)
def cached_put_chain(ticker, expiration):
    df = get_put_chain(ticker, expiration)

    df["retrieved_at_utc"] = datetime.now(
        timezone.utc
    ).isoformat()

    return df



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

data_source = st.radio(
    "Data Source",
    ["Manual", "Market data"],
    horizontal=True
)

# Keep the editor's base data fixed during each mode. When the
# source changes, use the last edited portfolio as the new base.
if "portfolio_editor_base" not in st.session_state:
    st.session_state["portfolio_editor_base"] = default_portfolio.copy()
    st.session_state["portfolio_editor_mode"] = data_source
    st.session_state["portfolio_editor_revision"] = 0

elif st.session_state["portfolio_editor_mode"] != data_source:
    st.session_state["portfolio_editor_base"] = st.session_state.get(
        "portfolio_editor_latest",
        st.session_state["portfolio_editor_base"]
    ).copy()
    st.session_state["portfolio_editor_mode"] = data_source
    st.session_state["portfolio_editor_revision"] += 1

edited_df = st.data_editor(
    st.session_state["portfolio_editor_base"],
    key=f"portfolio_editor_{st.session_state['portfolio_editor_revision']}",
    hide_index=True,
    num_rows="dynamic",
    disabled=["current_price"] if data_source == "Market data" else False,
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
        "current_price": (
            st.column_config.NumberColumn(
                "Current Price ($)",
                min_value=0.01
            )
            if data_source == "Manual"
            else None
        )
    }
)

# Retain even incomplete edits so switching modes cannot discard them.
st.session_state["portfolio_editor_latest"] = edited_df.copy()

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
    "purchase_price"
]

if data_source == "Manual":
    required_columns.append("current_price")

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
    col for col in required_columns
    if col != "ticker"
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
price_columns = ["purchase_price"]

if data_source == "Manual":
    price_columns.append("current_price")

if (edited_df[price_columns] <= 0).any().any():
    st.error("Stock prices must be greater than zero.")
    st.stop()


## Convert customer input to class
holdings = []
current_prices = {}
stock_quotes = []

for _, row in edited_df.iterrows():

    holding = StockHolding(
        ticker=row["ticker"],
        shares=int(row["shares"]),
        purchase_price=float(row["purchase_price"])
    )

    holdings.append(holding)

    if data_source == "Manual":
        current_prices[row["ticker"]] = float(
            row["current_price"]
        )

# Retrieve market prices outside the holdings loop
if data_source == "Market data":

    try:
        stock_quotes = [
            cached_latest_price(ticker)
            for ticker in edited_df["ticker"]
        ]

    except Exception:
        st.error(
            "Unable to retrieve market prices. "
            "Please try again or switch to Manual mode."
        )
        st.stop()

    current_prices = {
        quote["ticker"]: quote["price"]
        for quote in stock_quotes
    }

    st.caption(
        "Stock prices below are the latest available daily bars "
        "from Yahoo Finance, not verified real-time quotes."
    )

    st.dataframe(
        pd.DataFrame(stock_quotes),
        hide_index=True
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
    "Select Stock to Hedge",
    portfolio_df["ticker"].tolist()
)

option_metadata = None

if data_source == "Manual":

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

else:

    try:
        expirations = cached_expirations(hedged_ticker)

        # Exclude same-day expirations for this prototype
        today = datetime.now(
            ZoneInfo("America/New_York")
        ).date().isoformat()

        expirations = [
            expiration for expiration in expirations
            if expiration > today
        ]

        if not expirations:
            st.warning("No future expiration dates available.")
            st.stop()

        selected_expiration = st.selectbox(
            "Expiration Date",
            expirations,
            key=f"expiration_{hedged_ticker}"
        )

        puts_df = cached_put_chain(
            hedged_ticker,
            selected_expiration
        )

    except Exception:
        st.error(
            "Unable to retrieve the option chain. "
            "Please try again or switch to Manual mode."
        )
        st.stop()

    # Restrict this prototype to usable, two-sided
    # quotes for regular USD contracts
    available_puts = puts_df[
        (puts_df["contractSize"] == "REGULAR")
        & (puts_df["currency"] == "USD")
        & np.isfinite(puts_df["mid_price"])
        & (puts_df["mid_price"] > 0)
        & (puts_df["strike"] > 0)
    ].copy()

    if available_puts.empty:
        st.warning(
            "No contracts with usable bid/ask quotes. "
            "Please select another expiration date."
        )
        st.stop()

    st.dataframe(
        available_puts[
            [
                "contractSymbol",
                "strike",
                "bid",
                "ask",
                "mid_price",
                "impliedVolatility",
                "openInterest"
            ]
        ],
        hide_index=True
    )

    selected_contract = st.selectbox(
        "Select Put Contract",
        available_puts["contractSymbol"].tolist(),
        index=None,
        key=f"contract_{hedged_ticker}_{selected_expiration}"
    )

    if selected_contract is None:
        st.info("Select a contract to simulate its payoff.")
        st.stop()

    selected_put = available_puts.loc[
        available_puts["contractSymbol"] == selected_contract
    ].iloc[0]

    pricing_method = st.radio(
        "Premium Assumption",
        ["Midpoint", "Ask"],
        horizontal=True
    )

    strike_price = float(selected_put["strike"])

    if pricing_method == "Midpoint":
        premium_per_share = float(selected_put["mid_price"])
    else:
        premium_per_share = float(selected_put["ask"])

    st.metric("Strike Price", f"${strike_price:,.2f}")

    st.metric(
        "Premium per Share",
        f"${premium_per_share:,.2f}"
    )

    st.caption(
        "Market-sourced quotes may be delayed or stale. "
        "The selected premium is a simulation assumption, "
        "not a guaranteed execution price."
    )

    option_metadata = {
        "contract_symbol": selected_contract,
        "expiration": selected_expiration,
        "pricing_method": pricing_method,
        "retrieved_at_utc": selected_put["retrieved_at_utc"]
    }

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

# Construct LLM context from the current scenario
context = {
    "data_type": "Hypothetical expiration scenario",

    "portfolio_value": float(total_value),

    "hedged_ticker": hedged_ticker,

    "holdings": json.loads(
        scenario_df[
            [
                "ticker",
                "shares",
                "current_price",
                "expiry_price",
                "shock",
                "pnl"
            ]
        ].to_json(orient="records")
    ),

    "hedge": {
        "strike_price": float(strike_price),
        "premium_per_share": float(premium_per_share),
        "contracts": int(contract_count),
        "coverage_ratio": float(coverage_ratio)
    },

    "results": {
        key: float(value)
        for key, value in analyzed_dict.items()
    },

    "net_hedging_impact": float(hedging_benefit),

    "assumptions": [
        "Payoffs calculated at option expiration",
        "Standard 100-share option contracts",
        (
            "Prices and premiums are manually entered"
            if data_source == "Manual"
            else "Stock prices are market-sourced daily bars and "
                 "option premiums are based on available market quotes"
        ),
        "Transaction fees and taxes excluded"
    ]
}

st.divider()
st.subheader("AI Portfolio Assistant")

st.caption(
    "Ask questions about the current portfolio and hedging scenario. "
    "For educational purposes only."
)

context["market_data"] = {
    "data_source": data_source,
    "stock_quotes": stock_quotes,
    "option": option_metadata
}

# Create a consistent representation of the current scenario
scenario_key = json.dumps(
    context,
    sort_keys=True,
    allow_nan=False
)

# Initialize history or reset it when the scenario changes
if (
    "messages" not in st.session_state
    or st.session_state.get("scenario_key") != scenario_key
):
    st.session_state.messages = []
    st.session_state.scenario_key = scenario_key

if st.button("Clear Conversation"):
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Obtain user input
consent = st.checkbox(
    "I understand that my question, recent conversation history,"
    " and scenario data will be sent to the OpenAI API."
)

question = st.chat_input(
    "Ask a question about your portfolio...",
    disabled=not consent
)

if question:

    # Display the user's question
    with st.chat_message("user"):
        st.markdown(question)

    try:
        # Generate the assistant response
        with st.chat_message("assistant"):
            with st.spinner("Analyzing your portfolio..."):
                answer = explain_portfolio_with_tools(
                    context=context,
                    question=question,
                    portfolio_df=portfolio_df,
                    history=st.session_state.messages
                )

            st.markdown(answer)

        # Save successful conversation
        st.session_state.messages.extend([
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer}
        ])

    except OpenAIError:
        st.error(
            "Unable to generate an AI response. "
            "Please check your API configuration and try again."
        )
