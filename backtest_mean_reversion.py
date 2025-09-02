import pandas as pd
import numpy as np

# Load saved CSV file
file_path = "AAPL_data.csv"
df = pd.read_csv(file_path, parse_dates=["Date"], index_col="Date")

# Make sure data exists
if df.empty:
    raise ValueError("No data found in CSV file.")

# Mean reversion strategy: use Bollinger Bands
window = 20
df["SMA"] = df["Close"].rolling(window).mean()
df["StdDev"] = df["Close"].rolling(window).std()

df["Upper"] = df["SMA"] + (2 * df["StdDev"])
df["Lower"] = df["SMA"] - (2 * df["StdDev"])

# Generate trading signals
df["Signal"] = 0
df.loc[df["Close"] < df["Lower"], "Signal"] = 1   # Buy when price below lower band
df.loc[df["Close"] > df["Upper"], "Signal"] = -1  # Sell when price above upper band

# Forward fill positions
df["Position"] = df["Signal"].replace(to_replace=0, method="ffill")

# Calculate daily returns
df["Return"] = df["Close"].pct_change()

# Strategy returns
df["Strategy_Return"] = df["Position"].shift(1) * df["Return"]

# Sharpe Ratio
sharpe_ratio = np.sqrt(252) * (df["Strategy_Return"].mean() / df["Strategy_Return"].std())

# Percentage wins
df["Trade_Return"] = df["Position"].shift(1) * df["Return"]
wins = (df["Trade_Return"] > 0).sum()
total_trades = (df["Trade_Return"] != 0).sum()
win_rate = (wins / total_trades) * 100 if total_trades > 0 else 0

# Print results
print(f"Sharpe Ratio: {sharpe_ratio:.2f}")
print(f"Win Rate: {win_rate:.2f}%")
