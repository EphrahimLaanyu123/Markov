import pandas as pd
import numpy as np

# Load data
df = pd.read_csv("AAPL_data.csv", parse_dates=["Date"], index_col="Date")

# Parameters for strategy
short_window = 50
long_window = 200

# Calculate moving averages
df["SMA50"] = df["Close"].rolling(window=short_window).mean()
df["SMA200"] = df["Close"].rolling(window=long_window).mean()

# Generate signals: Buy when SMA50 crosses above SMA200, Sell when SMA50 crosses below
df["Signal"] = 0
df.loc[df["SMA50"] > df["SMA200"], "Signal"] = 1
df.loc[df["SMA50"] < df["SMA200"], "Signal"] = -1

# Calculate daily returns
df["Return"] = df["Close"].pct_change()
df["Strategy_Return"] = df["Signal"].shift(1) * df["Return"]

# Drop NaN values
df = df.dropna()

# Sharpe Ratio (assuming 252 trading days per year)
sharpe_ratio = np.sqrt(252) * (df["Strategy_Return"].mean() / df["Strategy_Return"].std())

# Win rate
df["Win"] = df["Strategy_Return"] > 0
win_rate = df["Win"].mean() * 100  # percentage

print("📈 Moving Average Crossover Strategy Backtest")
print(f"Sharpe Ratio: {sharpe_ratio:.2f}")
print(f"Win Rate: {win_rate:.2f}%")
