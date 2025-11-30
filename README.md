# Stock Trading Agent with LangGraph

A fully functional **AI Agent** that can:
- Get real-time (fictional) stock prices
- Buy stocks (simulated trading)
- Remember all previous purchases across conversations
- Calculate total amount spent
- Never loops infinitely (thanks to smart system prompt)
- Full observability with **LangSmith tracing**

Built with **LangGraph**, **LangChain**, **Groq (Llama 3.1 8B)**, and **LangSmith**.

![LangGraph](https://img.shields.io/badge/LangGraph-0.2+-blue)
![Groq](https://img.shields.io/badge/Groq-Llama3.1--8B-green)
![LangSmith](https://img.shields.io/badge/LangSmith-Tracing-orange)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)

## Features

- `get_stock_price(symbol)` → Returns current price (MSFT, AAPL, AMZN, RIL)
- `buy_stocks(symbol, quantity)` → Simulates purchase with confirmation
- Persistent memory between messages (`MemorySaver`)
- Full conversation history & purchase tracking
- Smart total spent calculation from history
- Automatic tracing in LangSmith
- Ready for **Human-in-the-Loop** (HITL) approval

## Requirements

- Python 3.10+
- Groq API key → https://console.groq.com
- (Optional but recommended) LangSmith account → https://smith.langchain.com

## Installation

```bash
git clone https://github.com/Baha-Bouazizi/stock-trading-agent.git
cd stock-trading-agent
