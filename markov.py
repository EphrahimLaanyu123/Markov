import numpy as np
import pandas as pd
import yfinance as yf
from sklearn.preprocessing import KBinsDiscretizer
import matplotlib.pyplot as plt

# ------------------------------
# Fetch Data
# ------------------------------
def get_data(ticker="AAPL", start="2020-01-01", end="2024-01-01"):
    df = yf.download(ticker, start=start, end=end)
    df = df.reset_index()  # Ensure Date is a column
    df = df[["Date", "Close"]]
    df["Return"] = df["Close"].pct_change()
    df.dropna(inplace=True)
    return df

# ------------------------------
# Discretize returns into states
# ------------------------------
def discretize_returns(returns, n_bins=5):
    """
    Convert continuous returns into discrete states.
    """
    est = KBinsDiscretizer(n_bins=n_bins, encode="ordinal", strategy="quantile")
    states = est.fit_transform(returns.values.reshape(-1, 1)).astype(int).flatten()
    return states, est

# ------------------------------
# Build Markov Transition Matrix
# ------------------------------
def build_transition_matrix(states, n_states):
    """
    Build transition probability matrix.
    """
    matrix = np.zeros((n_states, n_states))
    for (i, j) in zip(states[:-1], states[1:]):
        matrix[i, j] += 1
    matrix = matrix / matrix.sum(axis=1, keepdims=True)
    return np.nan_to_num(matrix)

# ------------------------------
# Generate trading signals
# ------------------------------
def trading_strategy(df, states, transition_matrix):
    """
    Simple strategy:
    - If most probable next state implies positive return -> Buy
    - Else -> Sell
    """
    signals = []
    for i in range(len(states) - 1):
        current_state = states[i]
        next_probs = transition_matrix[current_state]
        best_next_state = np.argmax(next_probs)

        # Buy if future state expected higher than current
        if best_next_state > current_state:
            signals.append(1)   # long
        else:
            signals.append(-1)  # short
    signals.append(0)  # last one no trade
    df["Signal"] = signals
    return df

# ------------------------------
# Backtest Strategy
# ------------------------------
def backtest(df):
    df["Strategy_Return"] = df["Signal"].shift(1) * df["Return"]
    df.dropna(inplace=True)

    cumulative_strategy = (1 + df["Strategy_Return"]).cumprod()
    cumulative_buyhold = (1 + df["Return"]).cumprod()

    sharpe_ratio = np.sqrt(252) * df["Strategy_Return"].mean() / df["Strategy_Return"].std()

    win_rate = (df["Strategy_Return"] > 0).sum() / len(df["Strategy_Return"])

    return cumulative_strategy, cumulative_buyhold, sharpe_ratio, win_rate

# ------------------------------
# Main
# ------------------------------
if __name__ == "__main__":
    try:
        df = get_data("AAPL")

        states, est = discretize_returns(df["Return"], n_bins=5)

        transition_matrix = build_transition_matrix(states, n_states=5)

        df = trading_strategy(df, states, transition_matrix)

        strategy_curve, buyhold_curve, sharpe, win_rate = backtest(df)

        print(f"Sharpe Ratio: {sharpe:.2f}")
        print(f"Win Rate: {win_rate:.2%}")

        plt.figure(figsize=(10, 6))
        plt.plot(df["Date"], strategy_curve, label="Markov Strategy")
        plt.plot(df["Date"], buyhold_curve, label="Buy & Hold")
        plt.legend()
        plt.title("Markov Chain Trading Strategy vs Buy & Hold")
        plt.show()

    except Exception as e:
        print("An unexpected error occurred:", e)
