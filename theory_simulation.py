import numpy as np
import matplotlib.pyplot as plt
import scipy.stats as si

# ==========================================
# CONFIGURATION: The "Nvidia" Scenario
# ==========================================
np.random.seed(42)  # For reproducible results

S0 = 100.0       # Current Stock Price ($)
K = 110.0        # Strike Price ($)
T = 1.0          # Time to maturity (1 year)
r = 0.05         # Risk-Free Rate (5% - The "Bank" Rate)
sigma = 0.40     # Volatility (40% - High, like Tech/Crypto)
mu = 0.15        # Real World Expected Return (15% - Bullish Investor Opinion)

N_SIMS = 10000   # Number of simulations
N_STEPS = 252    # Daily steps in a year

# ==========================================
# 1. THE BENCHMARK: Black-Scholes Formula
# ==========================================
# This calculates the "True" theoretical price using the analytical formula.
def black_scholes_call(S, K, T, r, sigma):
    d1 = (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    call = (S * si.norm.cdf(d1, 0.0, 1.0) - K * np.exp(-r * T) * si.norm.cdf(d2, 0.0, 1.0))
    return call

bs_price = black_scholes_call(S0, K, T, r, sigma)

# ==========================================
# 2. MONTE CARLO: Simulating The Two Worlds
# ==========================================

dt = T / N_STEPS
# Generate random Brownian motions (Z)
Z = np.random.normal(0, 1, (N_SIMS, N_STEPS))

# --- World A: The Physical World (Real Life) ---
# Drift = mu (15%). Investors demand high returns for risk.
# We simulate paths where the stock trends upwards aggressively.
real_paths = np.zeros((N_SIMS, N_STEPS + 1))
real_paths[:, 0] = S0
for t in range(1, N_STEPS + 1):
    real_paths[:, t] = real_paths[:, t-1] * np.exp((mu - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * Z[:, t-1])

# --- World B: The Risk-Neutral World (The "Hack") ---
# Drift = r (5%). Investors are robots who only expect the bank rate.
# We simulate paths where the stock drifts slowly, like a bond.
neutral_paths = np.zeros((N_SIMS, N_STEPS + 1))
neutral_paths[:, 0] = S0
for t in range(1, N_STEPS + 1):
    neutral_paths[:, t] = neutral_paths[:, t-1] * np.exp((r - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * Z[:, t-1])

# ==========================================
# 3. CALCULATE PAYOFFS & DISCOUNTING
# ==========================================

# Get the final stock prices at time T (the last step)
ST_real = real_paths[:, -1]
ST_neutral = neutral_paths[:, -1]

# Calculate Option Payoff: Max(S - K, 0)
payoffs_real = np.maximum(ST_real - K, 0)
payoffs_neutral = np.maximum(ST_neutral - K, 0)

# Discount back to today using risk-free rate (r)
# Note: In the real world, we SHOULD discount at a higher rate (mu), 
# but determining that rate is impossible. If we use 'r' with 'mu' drift, we overprice.
price_using_real_drift = np.mean(payoffs_real) * np.exp(-r * T)
price_using_neutral_drift = np.mean(payoffs_neutral) * np.exp(-r * T)

# ==========================================
# 4. VISUALIZATION
# ==========================================
plt.style.use('dark_background')
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))

# Plot 1: The Paths (First 50 paths only to avoid clutter)
ax1.plot(real_paths[:50].T, color='#FF4C4C', alpha=0.3, linewidth=0.8) # Red = Risky/Real
ax1.plot(neutral_paths[:50].T, color='#4CFF4C', alpha=0.3, linewidth=0.8) # Green = Risk Neutral
ax1.set_title(f'Monte Carlo Paths: Real World ({mu*100}%) vs Risk Neutral ({r*100}%)', fontsize=14)
ax1.set_xlabel('Time Steps (Days)')
ax1.set_ylabel('Stock Price ($)')
ax1.grid(True, alpha=0.2)
# Custom legend
from matplotlib.lines import Line2D
custom_lines = [Line2D([0], [0], color='#FF4C4C', lw=2),
                Line2D([0], [0], color='#4CFF4C', lw=2)]
ax1.legend(custom_lines, ['Physical World (mu=15%)', 'Risk Neutral World (r=5%)'])

# Plot 2: The Distributions at Expiry
ax2.hist(ST_real, bins=50, alpha=0.5, color='#FF4C4C', label='Real World Dist.', density=True)
ax2.hist(ST_neutral, bins=50, alpha=0.5, color='#4CFF4C', label='Risk Neutral Dist.', density=True)
ax2.axvline(x=K, color='white', linestyle='--', label=f'Strike Price ${K}')
ax2.set_title('Probability Distribution at Expiration', fontsize=14)
ax2.set_xlabel('Stock Price at Expiration')
ax2.set_ylabel('Probability Density')
ax2.legend()
ax2.grid(True, alpha=0.2)

plt.tight_layout()

# ==========================================
# 5. OUTPUT RESULTS
# ==========================================
print("-" * 60)
print(f"THE RISK NEUTRAL VALUATION EXPERIMENT")
print("-" * 60)
print(f"1. True Market Price (Black-Scholes):   ${bs_price:.2f}")
print(f"2. Risk Neutral Monte Carlo Price:      ${price_using_neutral_drift:.2f}  <-- MATCHES!")
print(f"3. Real World Monte Carlo Price:        ${price_using_real_drift:.2f}  <-- WRONG!")
print("-" * 60)
print("\nINTERPRETATION:")
print("Notice that using the Real World drift (15%) results in a price that is")
print(f"significantly higher (${price_using_real_drift:.2f}) than the market price (${bs_price:.2f}).")
print("This represents your subjective optimism. The market cannot trade on your optimism.")
print("It trades on the cost of hedging, which is found via the Risk Neutral (5%) path.")
print("-" * 60)

plt.show()

