
# AI Portfolio Hedging Assistant

An educational Python application for analyzing stock
portfolio risk and exploring options-based hedging strategies.

## Project Motivation

This project explores how protective puts and other options
strategies can help investors manage downside exposure
in concentrated stock portfolios.

It also demonstrates end-to-end Python development,
quantitative modeling, automated testing, and,
eventually, LLM-powered financial explanations.

## Current Features

- Protective put profit/loss calculation at expiration
- Unit tests covering rising, falling, and unchanged prices

## Technology Stack

- Python 3.12
- pytest
- Git / GitHub

Planned: pandas, NumPy, Streamlit, LLM API integration.

## Getting Started

Create a Python 3.12 environment and install pytest:

```bash
python -m pip install pytest
```

Run the tests from the project root:

```bash
python -m pytest -q
```

## Roadmap

1. Portfolio holdings and concentration analysis
2. Market scenario simulation
3. Options hedging strategy comparison
4. Interactive Streamlit dashboard
5. LLM explanations and evaluation

## Limitations

Current calculations assume fully covered protective puts
and evaluate their payoffs at expiration.

They do not include transaction fees, live market prices,
or early exercise behavior.

This project is for education and research, not
personalized investment advice.


## Interactive Streamlit Dashboard

The application provides an interactive interface
for exploring stock portfolio risk and protective
put hedging strategies.

### Features

- Add, edit, and remove stock holdings
- Calculate portfolio value and concentration (HHI)
- Select individual stocks to hedge
- Simulate stock prices at option expiration
- Compare hedged and unhedged portfolio P&L
- Visualize protective put payoff scenarios
- Validate portfolio inputs

### Dashboard Preview

![Streamlit Dashboard](docs/images/streamlit_dashboard.png)

### Run Locally

Install the project dependencies:

```bash
python -m pip install -r requirements.txt
```

Launch the dashboard:

```bash
python -m streamlit run app.py
```

### Current Limitations

- Stock prices and put premiums are manually entered.
- The model assumes full per-share put coverage.
- Standard 100-share option contracts are not yet modeled.
- Calculations represent outcomes at option expiration.
- Transaction fees and taxes are excluded.

This project is intended for educational and
research purposes.



## Portfolio Hedging Visualization

The chart below compares portfolio profit and loss
with and without a protective put on Amazon.

The example uses hypothetical prices and assumes
the option is held to expiration.

![Portfolio hedging comparison](docs/images/portfolio_hedging_comparison.png)

### Example Assumptions

- Amazon current price: $250
- Amazon shares: 100
- Put strike price: $230
- Put premium: $8 per share
- Google stock price change: -10%

### Key Observations

- Below the $230 strike, the protective put
  offsets further losses on Amazon.
- Above the strike, the put expires worthless.
- The hedge costs $800 in premium.
- Google's losses remain unhedged.

