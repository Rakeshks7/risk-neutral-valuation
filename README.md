# Risk Neutral Valuation Engine 📊

A Python-based financial engineering tool that demonstrates **Risk Neutral Valuation (RNV)** using real-time market data. This project bridges the gap between theoretical Black-Scholes pricing and practical market application.

## 🚀 Overview

In modern quantitative finance, derivatives are not priced based on investor "expectations" of growth, but rather on the cost of hedging volatility. This project visualizes this concept by:

1.  **Scanning Real-Time Markets:** Fetches live data for US Tech stocks, Indian (NSE) equities, and Global Indices via the `yfinance` API.
2.  **Calculating Volatility:** Computes real-time annualized volatility ($\sigma$) based on historical log returns.
3.  **The "Two Worlds" Simulation:** A Monte Carlo engine that compares:
    * **The Physical World:** Where investors are risk-averse and demand premiums.
    * **The Risk-Neutral World:** Where arbitrage forces the expected return to the risk-free rate.

## 🛠 Features

* **Real-Time Scanner:** Instant Black-Scholes pricing for NIFTY 50, S&P 500, and Custom Tickers.
* **Monte Carlo Engine:** Simulates 5,000+ paths to prove RNV convergence.
* **Visualization:** Plots probability density functions (PDFs) comparing Real vs. Risk-Neutral measures.

## 📦 Installation

1.  Clone the repository:
    ```bash
    git clone [https://github.com/YOUR_USERNAME/risk-neutral-valuation.git](https://github.com/YOUR_USERNAME/risk-neutral-valuation.git)
    cd risk-neutral-valuation
    ```

2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

## 💻 Usage

**To run the Real-Time Market Scanner:**
```bash
python rnv_scanner.py

**To run the Theory Visualization (Charts):**
```bash
python theory_simulation.py


## ⚠️ Disclaimer
EDUCATIONAL PURPOSES ONLY.

This software is designed strictly for educational and research purposes to demonstrate financial engineering concepts (specifically Risk Neutral Valuation and Monte Carlo simulations).

Not Financial Advice: Nothing in this repository constitutes financial, investment, legal, or tax advice. The prices calculated are theoretical approximations and should not be used for trading decisions.

Data Accuracy: Market data is fetched via third-party APIs (yfinance) and may be delayed, inaccurate, or incomplete.

Model Limitations: The models implemented (Black-Scholes, Geometric Brownian Motion) rely on assumptions (constant volatility, risk-free rates) that may not hold in real-world market conditions.

The author is not responsible for any financial losses incurred from the use of this code.

## 👨‍💻 Author

Rakesh ks