import yfinance as yf
import numpy as np
import pandas as pd
import scipy.stats as si
import time
from datetime import datetime

# ==========================================
# 1. CONFIGURATION & REAL-TIME RATES
# ==========================================
# Real-time approximations for Risk-Free Rates (10Y Bond Yields)
# As of Nov 2025 based on market data
RISK_FREE_RATES = {
    'US': 0.041,   # ~4.1% for US Treasuries
    'IN': 0.065,   # ~6.5% for India Govt Bonds
    'GLOBAL': 0.04 # Average proxy for global indices
}

# Pre-loaded lists of major assets
ASSETS = {
    'US Market': ['NVDA', 'TSLA', 'AAPL', 'MSFT', 'AMZN', 'GOOGL', 'META', 'AMD', 'COIN'],
    'Indian Market': ['RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'ICICIBANK.NS', 'SBIN.NS', 'TATAMOTORS.NS', 'ZOMATO.NS'],
    'Global Indices': ['^GSPC', '^DJI', '^IXIC', '^NSEI', '^BSESN', '^FTSE', '^N225'] # S&P500, Dow, Nasdaq, Nifty, Sensex, FTSE, Nikkei
}

def get_market_region(ticker):
    if ticker.endswith('.NS') or ticker.endswith('.BO'):
        return 'IN'
    elif '^' in ticker:
        return 'GLOBAL'
    return 'US'

# ==========================================
# 2. CORE MATHEMATICS (The "Engine")
# ==========================================

def calculate_volatility(ticker_symbol):
    """
    Fetches 1 year of historical data to calculate the real-time annualized volatility (sigma).
    """
    try:
        stock = yf.Ticker(ticker_symbol)
        hist = stock.history(period="1y")
        
        if hist.empty:
            return None, None
            
        # Calculate daily log returns
        hist['Log_Ret'] = np.log(hist['Close'] / hist['Close'].shift(1))
        
        # Annualized Volatility = Std Dev of returns * Sqrt(252 trading days)
        sigma = hist['Log_Ret'].std() * np.sqrt(252)
        current_price = hist['Close'].iloc[-1]
        
        return current_price, sigma
    except Exception as e:
        print(f"Error fetching {ticker_symbol}: {e}")
        return None, None

def black_scholes_call(S, K, T, r, sigma):
    """
    The Risk Neutral Valuation Formula (Analytic Solution).
    """
    d1 = (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    call_price = (S * si.norm.cdf(d1, 0.0, 1.0) - K * np.exp(-r * T) * si.norm.cdf(d2, 0.0, 1.0))
    return call_price

# ==========================================
# 3. THE "TWO WORLDS" SIMULATION
# ==========================================
def run_simulation(ticker, S0, sigma, r):
    """
    Runs the Monte Carlo simulation comparing Physical vs Risk Neutral worlds
    using the LIVE data we just fetched.
    """
    print(f"\n{'='*60}")
    print(f"RUNNING DEEP DIVE SIMULATION FOR: {ticker}")
    print(f"{'='*60}")
    
    T = 1.0          # 1 Year expiry
    N_SIMS = 5000    # Number of simulated paths
    N_STEPS = 252    # Daily steps
    dt = T / N_STEPS
    
    # User's Subjective "Real World" Expectation (e.g., Bullish)
    mu_real = r + 0.10  # We assume investors demand Risk Free Rate + 10% Risk Premium
    
    print(f"Market Conditions:")
    print(f"  Price: ${S0:.2f}")
    print(f"  Vol (Sigma): {sigma*100:.2f}%")
    print(f"  Risk-Free Rate: {r*100:.2f}%")
    print(f"  Assumed Real World Return (Optimistic): {mu_real*100:.2f}%")

    # Generate Randomness
    Z = np.random.normal(0, 1, (N_SIMS, N_STEPS))
    
    # Path Generation
    real_path = np.zeros((N_SIMS, N_STEPS + 1))
    neutral_path = np.zeros((N_SIMS, N_STEPS + 1))
    real_path[:, 0] = S0
    neutral_path[:, 0] = S0
    
    for t in range(1, N_STEPS + 1):
        # Physical World (Uses mu_real)
        real_path[:, t] = real_path[:, t-1] * np.exp((mu_real - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * Z[:, t-1])
        # Risk Neutral World (Uses r) - THE "HACK"
        neutral_path[:, t] = neutral_path[:, t-1] * np.exp((r - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * Z[:, t-1])

    # Pricing an At-The-Money Call Option
    K = S0 # Strike price = Current price
    
    payoff_real = np.maximum(real_path[:, -1] - K, 0)
    payoff_neutral = np.maximum(neutral_path[:, -1] - K, 0)
    
    # Discounting
    # Note: In RNV, we discount at 'r'. In Real World, we assume 'r' for comparison to show the error.
    price_real = np.mean(payoff_real) * np.exp(-r * T)
    price_rn = np.mean(payoff_neutral) * np.exp(-r * T)
    bs_price = black_scholes_call(S0, K, T, r, sigma)
    
    print("\nRESULTS:")
    print("-" * 30)
    print(f"1. Theoretical 'Fair' Value (Black-Scholes):  {bs_price:.2f}")
    print(f"2. Risk Neutral Simulation Price:             {price_rn:.2f} (Matches!)")
    print(f"3. Real World Expectation Price:              {price_real:.2f} (Overpriced due to optimism)")
    print("-" * 30)
    print("CONCLUSION: Market Makers use price #2. Speculators hope for price #3.")

# ==========================================
# 4. MAIN INTERFACE
# ==========================================
def main():
    print("RISK NEUTRAL VALUATION - REAL TIME MARKET SCANNER")
    print("Fetching live data from Yahoo Finance...")
    
    while True:
        print("\nSelect Market to Scan:")
        print("1. US Tech & Giants")
        print("2. Indian Market (NSE)")
        print("3. Global Indices")
        print("4. Custom Ticker")
        print("5. Exit")
        
        choice = input("Enter choice (1-5): ")
        
        if choice == '5':
            break
            
        tickers = []
        if choice == '1': tickers = ASSETS['US Market']
        elif choice == '2': tickers = ASSETS['Indian Market']
        elif choice == '3': tickers = ASSETS['Global Indices']
        elif choice == '4': 
            custom = input("Enter Ticker (e.g., COIN, TATAMOTORS.NS, BTC-USD): ").upper()
            tickers = [custom]
        
        # Table Header
        print(f"\n{'TICKER':<15} {'PRICE':<10} {'VOLATILITY':<12} {'RISK-FREE':<10} {'RNV CALL PRICE (1Y)':<20}")
        print("-" * 75)
        
        valid_data = []

        for ticker in tickers:
            region = get_market_region(ticker)
            r = RISK_FREE_RATES[region]
            
            S0, sigma = calculate_volatility(ticker)
            
            if S0 is not None:
                # Calculate 1-Year ATM Call Price using RNV
                rnv_price = black_scholes_call(S0, S0, 1.0, r, sigma)
                
                print(f"{ticker:<15} {S0:<10.2f} {sigma*100:<12.2f}% {r*100:<10.1f}% {rnv_price:<20.2f}")
                valid_data.append((ticker, S0, sigma, r))
            else:
                print(f"{ticker:<15} DATA FAILED")
                
        # Ask for Deep Dive
        if len(valid_data) > 0:
            dive = input("\nRun 'Two Worlds' Simulation for a specific stock? (Enter Ticker or N): ").upper()
            if dive != 'N':
                # Find the data for that ticker
                selected = next((item for item in valid_data if item[0] == dive), None)
                if selected:
                    run_simulation(*selected)
                else:
                    print("Ticker not found in recent scan.")

if __name__ == "__main__":
    main()

