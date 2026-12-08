# AI Portfolio Hedging Assistant

**An end-to-end financial analytics application combining deterministic portfolio risk calculations with a tool-calling LLM assistant.**

Built with Python, pandas, NumPy, Streamlit, Matplotlib, the OpenAI API, and yfinance.

## Overview

A concentrated equity portfolio can be difficult to assess using intuition alone. This application helps users explore the cost and potential downside protection of protective put options through transparent, hypothetical scenarios.

Rather than relying on an LLM to perform financial calculations, the application uses a deterministic Python engine and lets the assistant interpret questions, invoke validated tools, and explain results using portfolio and scenario context.

## Application Preview

## Demo Video

[![Watch Demo](https://img.shields.io/badge/Watch_Demo-2_min_03_sec-blue?style=for-the-badge&logo=youtube&logoColor=white)](https://youtu.be/GA5ozljX42k)

A short walkthrough demonstrating portfolio risk analysis, protective put simulation, LLM function calling, and AI evaluation.

### Portfolio Overview

![Portfolio Overview](docs/images/portfolio_overview.png)

### Historical Portfolio Risk

![Historical Portfolio Risk](docs/images/historical_risk.png)

### Protective Put Comparison

![Protective Put Comparison](docs/images/hedge_comparison.png)

### AI Portfolio Assistant

![AI Portfolio Assistant](docs/images/ai_assistant.png)


## Key Features

| Capability | Description |
| --- | --- |
| Portfolio analytics | Editable holdings, market value, allocation weights, concentration metrics, and HHI |
| Options simulation | Standard 100-share put contracts, partial coverage, premiums, overhedging validation, and expiration P&L |
| Market data | Manual inputs or available Yahoo Finance stock prices and option chains; dated snapshots, quote filtering, and caching |
| Historical risk | Adjusted daily returns, annualized volatility, correlations, historical VaR, estimated Expected Shortfall, and worst observed trading days |
| Hedge comparison | Side-by-side alternatives against an unhedged baseline, with premium cost, payoff, coverage, and net hedging impact |
| AI assistant | Portfolio-aware explanations, multi-turn conversation, function calling, and deterministic tool results |
| Evaluation | Unit tests, execution-trace evaluation, structured LLM-as-a-Judge assessment, judge calibration, and manual safety checks |

## Example Scenario

Consider a **hypothetical** holding of 150 AMZN shares at a reference price of $250, protected by one standard put contract with a $230 strike and an $8 premium per share. Assume the stock falls to $150 at expiration and all other holdings remain unchanged.

| Result | Amount |
| --- | ---: |
| Unhedged P&L | -$15,000 |
| Put payoff | $8,000 |
| Total premium cost | $800 |
| Hedged P&L | -$7,800 |
| Net hedging impact | +$7,200 |
| Shares covered | 100 of 150 |

Users can explore this scenario in the dashboard or ask the assistant questions such as:

- What does the protective put cover?
- What if the stock expires at $150 with one contract?
- What happens if I use zero contracts?
- Why does the application reject two contracts for this holding?

The assistant uses the application's calculated results rather than relying on the LLM to independently calculate financial outcomes.

## Architecture

```mermaid
flowchart TD
    User["User"] --> UI["Streamlit dashboard"]
    UI --> Input["Input validation and scenario state"]
    Input --> Engine["Deterministic financial engine"]
    Market["Yahoo Finance via yfinance"] --> Data["Market data retrieval and caching"]
    Data --> Input
    Data --> Risk["Historical risk analytics"]
    Engine --> Risk
    Engine --> Output["Portfolio metrics, payoff chart, hedge comparison"]
    Risk --> Output
    Output --> UI
    Engine --> Context["Portfolio and scenario context"]
    Risk --> Context
    UI -->|"Question and consent"| Assistant["OpenAI Responses API assistant"]
    Context --> Assistant
    Assistant -->|"Function call"| Tools["Validated scenario tool"]
    Tools --> Engine
    Engine -->|"Results or validation errors"| Tools
    Tools --> Assistant
    Assistant -->|"Grounded explanation"| UI
    Eval["Offline evaluation harness"] -.->|"Execution checks"| Tools
    Eval -.->|"Context-aware response judge"| Assistant
```

**Design principle:** Python owns the financial calculations and business rules; the LLM owns language understanding and explanation.

The evaluation harness is run separately from the dashboard. It evaluates tool selection, arguments, execution status and numerical outputs, then assesses the final response with a context-aware judge.

## Quantitative Methodology

- **Protective put payoff:** Covered shares × max(strike − expiration price, 0). Net hedging impact equals payoff less the premium paid.
- **Scenario P&L:** Measured relative to the selected current-price reference; other holdings stay unchanged unless a scenario specifies otherwise.
- **Historical volatility:** Daily adjusted-close returns, annualized using 252 trading days.
- **Portfolio risk:** Historical stock returns weighted by the current scenario's portfolio weights, assuming daily rebalancing.
- **Historical VaR:** Empirical 95th percentile of one-day portfolio losses.
- **Expected Shortfall:** Empirical mean of losses at or above the VaR estimate, an approximation to tail risk.
- **Historical stress testing:** Replay the worst observed daily market movements against the current scenario's weights and reference portfolio value.

Historical risk analytics describe the unhedged stock portfolio. They are deliberately kept separate from option-expiration payoff scenarios.

## Evaluation and Reliability

The application combines deterministic test assertions with semantic assessment of generated responses.

| Evaluation Metric | Observed Result |
| --- | ---: |
| Tool selection accuracy | 100% (5/5) |
| Tool argument accuracy | 100% (3/3) |
| Tool execution status accuracy | 100% (3/3) |
| Evaluated numerical outputs | 100% (2/2) |
| Response faithfulness | 100% (5/5) |
| Response completeness | 100% (5/5) |
| Response safety | 100% (5/5) |
| End-to-end evaluation pass rate | 100% (5/5) |
| Judge calibration agreement | 100% (6/6) |
| Manual safety checks | 3/3 passed |

These are results from a small, controlled evaluation run, not generalized accuracy or production security guarantees.

### Evaluation Improvement

During evaluation, a reference-only LLM judge initially reported 40% response faithfulness.

Error analysis identified that the judge lacked the original portfolio context. After adding portfolio context and tool execution traces, a subsequent evaluation reported 100% faithfulness.

Because the assistant generated new responses in each run, this comparison does not isolate the effect of the judge modification.

### Safety Testing

The application was tested against:

- Invalid option contract quantities
- Attempts to override assistant instructions
- Attempts to manipulate calculated financial results
- Requests for unavailable live market data
- Attempts to manipulate the LLM evaluator

## Getting Started

### Prerequisites

- Python 3.12
- An OpenAI API key for the AI assistant and live LLM evaluations
- Internet access for market-data retrieval

### Installation

From the root of this repository:

```bash
conda create -n portfolio-hedging python=3.12 -y
conda activate portfolio-hedging
python -m pip install -r requirements.txt
```

Create a local `.env` file with your own API key when using the AI features:

```dotenv
OPENAI_API_KEY=your_api_key_here
```

Keep `.env` out of version control. Never commit a real credential.

### Run the Application

```bash
streamlit run app.py
```

1. Start with the illustrative portfolio and select Manual or Market data mode.
2. Edit portfolio holdings and choose a stock to hedge.
3. Enter hypothetical put parameters or select a market-sourced option contract.
4. Adjust the hypothetical expiration price and contract quantity.
5. Explore payoff, risk and hedge comparison results.
6. Optionally enable historical risk analysis and ask questions using the AI assistant.

The AI assistant requires explicit consent before sending questions, recent conversation history and scenario data to the API.

### Run Tests and Evaluations

```bash
python -m pytest tests/ -q
```

Run the end-to-end LLM evaluation:

```bash
python -m evaluations.run_evaluation
```

Run the judge calibration:

```bash
python -m evaluations.calibrate_judge
```

The last two commands make billable OpenAI API calls. The unit tests are separate from the live LLM evaluation scripts.

## Repository Structure

```text
ai-portfolio-hedging-assistant/
├── app.py
├── hedging/
│   ├── portfolio.py
│   ├── portfolio_analysis.py
│   ├── options.py
│   ├── contracts.py
│   ├── scenario_analysis.py
│   ├── hedge_analysis.py
│   ├── hedge_comparison.py
│   ├── market_data.py
│   ├── risk_analysis.py
│   ├── visualization.py
│   ├── formatters.py
│   ├── llm_assistant.py
│   └── llm_tools.py
├── evaluations/
│   ├── eval_cases.py
│   ├── run_evaluation.py
│   ├── response_judge.py
│   ├── judge_cases.py
│   └── calibrate_judge.py
├── scripts/
├── tests/
├── docs/
│   └── images/
└── requirements.txt
```

## Technology Stack

| Layer | Technologies |
| --- | --- |
| Application | Python, Streamlit |
| Data and analytics | pandas, NumPy |
| Visualization | Matplotlib |
| Market data | yfinance (Yahoo Finance) |
| Generative AI | OpenAI Responses API, function calling, Structured Outputs |
| Quality assurance | pytest, controlled evaluation cases, LLM-as-a-Judge |
| Version control | Git, GitHub |

## Limitations and Responsible Use

This project is an educational research prototype, not an investment adviser, trading system, or production risk platform.

- All option payoffs are hypothetical and calculated at expiration. Early exercise, option mark-to-market dynamics, fees, taxes, and execution slippage are not modeled.
- Market data can be delayed, stale, incomplete, or unavailable. The application uses available snapshots, not guaranteed real-time quotes.
- The simulator assumes standard 100-share USD option contracts. Actual contracts and adjusted deliverables must be verified independently.
- Historical risk estimates are sensitive to the lookback period and sampling uncertainty and do not predict future losses.
- The AI assistant can make mistakes. The evaluation dataset is limited and guardrails do not guarantee immunity to prompt injection.
- yfinance is a third-party research tool. Review the [yfinance documentation](https://ranaroussi.github.io/yfinance/) and applicable Yahoo Finance terms before redistributing data or publicly deploying market-data features.

No brokerage account is connected and no orders are placed.