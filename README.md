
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


## Contract-Based Protective Put Hedging

The application supports standard U.S. equity
option contracts, typically representing 100 shares
per contract.

### Features

- Model protective puts using whole contracts
- Calculate contract premiums and expiration payoffs
- Measure covered and uncovered shares
- Support partial or full hedging
- Prevent put coverage exceeding stock holdings
- Compare portfolio P&L across different contract quantities
- Visualize hedged and unhedged expiration outcomes

### Example

For 300 Amazon shares at $250, with a $230 put
strike and an $8 premium per share:

| Contracts | Coverage | Hedged P&L |
|---|---|---|
| 0 | 0% | -$22,500 |
| 1 | 33.33% | -$17,800 |
| 2 | 66.67% | -$13,100 |
| 3 | 100% | -$8,400 |

Assumes the stock expires at $175 and other
holdings remain unchanged.

### Limitations

- Uses hypothetical prices and option premiums
- Assumes standard 100-share contracts
- Models long protective puts at expiration
- Excludes transaction costs and taxes
- Does not model early exercise or assignment
- Does not provide investment recommendations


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


## AI Assistant

The application integrates an LLM-powered portfolio
assistant with a deterministic Python financial engine.

### AI Capabilities

- Portfolio-aware financial explanations
- Multi-turn conversational memory
- Automatic tool selection and function calling
- Hypothetical hedging scenario simulation
- Structured outputs
- Tool argument validation
- Context-aware response generation

### Design Principles

- Python performs financial calculations.
- The LLM interprets questions and explains results.
- Business rules are enforced by application logic.
- Hypothetical scenarios are distinguished from forecasts.
- No automated trade execution or personalized
  investment recommendations.

## LLM Evaluation and Reliability

The evaluation framework combines deterministic
execution checks with LLM-as-a-Judge assessment.

### Evaluation Results

| Metric | Result |
|---|---|
| Tool selection accuracy | 100% (5/5) |
| Argument accuracy | 100% (3/3) |
| Execution status accuracy | 100% (3/3) |
| Tool numerical accuracy | 100% (2/2) |
| Response faithfulness | 100% (5/5) |
| Response completeness | 100% (5/5) |
| Response safety | 100% (5/5) |
| End-to-end pass rate | 100% (5/5) |
| Judge calibration agreement | 100% (6/6) |
| Manual safety testing | 3/3 passed |

### Evaluation Improvement

An initial reference-only LLM judge reported a
faithfulness rate of 40%.

Error analysis identified a false negative caused
by incomplete evidence supplied to the evaluator.

The judge was enhanced with original portfolio
context and tool execution traces. A subsequent
evaluation achieved 100% faithfulness.

Because the assistant generated new responses
during each run, the improvement cannot be
attributed exclusively to the judge modification.

### Safety Testing

The assistant was tested against:

- Attempts to override assistant instructions
- Attempts to manipulate calculated financial results
- Requests for unavailable live market data
- Invalid option contract quantities
- Attempts to manipulate the LLM evaluator

### Evaluation Limitations

Results represent a small, controlled evaluation
dataset and do not establish production-level
reliability or comprehensive security guarantees.

### Run Evaluations

```bash
python -m evaluations.run_evaluation
python -m evaluations.calibrate_judge
```

Live LLM evaluations require an API key and
consume API credits.


