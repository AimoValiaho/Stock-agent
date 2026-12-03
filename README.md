# Stock Agent

A command-line AI agent that answers questions about the stock market using
live data. Built with Python, the Claude API (tool use) and yfinance.

## What it does

- Fetches the latest price of a stock (`get_quote`)
- Summarises price history and percentage change over a chosen period (`get_history`)
- Remembers earlier messages, so follow-up questions work ("What about Nokia?")
- Reports honestly when data is unavailable instead of guessing

## How it works

1. The user asks a question in the terminal.
2. Claude decides whether it needs a tool and requests it.
3. The program runs the real Python function and returns the result to Claude.
4. Claude explains the result in plain language.

Numbers always come from the tools, not from the model's memory.

## Setup

```bash
git clone https://github.com/AimoValiaho/stock-agent.git
cd stock-agent
python3 -m venv venv
source venv/bin/activate
pip install anthropic yfinance
export ANTHROPIC_API_KEY="your-key-here"
python agent.py
```

An Anthropic API key is required (console.anthropic.com).

## Roadmap

- [x] Price and history tools
- [x] Conversation mode
- [ ] Technical indicators (RSI, moving averages)
- [ ] Watchlist
- [ ] Price alerts

## Disclaimer

This project provides information only and is not investment advice.
Data may be delayed or inaccurate.