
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
