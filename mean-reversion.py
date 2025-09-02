import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os


def fetch_data(symbol: str, start: str, end: str) -> pd.DataFrame:
    """
    Fetch historical stock data using yfinance and flatten columns if needed.
    """
    try:
        print(f"Fetching data for {symbol} from {start} to {end}...")
        data = yf.download(symbol, start=start, end=end, progress=False)

        if data.empty:
            raise ValueError(f"No data found for {symbol} in given date range.")

        # Flatten multi-index columns if present (for single tickers)
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = [col[0] for col in data.columns]

        # Save raw data to CSV in the same folder as this script
        filename = f"{symbol}_data.csv"
        filepath = os.path.join(os.getcwd(), filename)
        data.to_csv(filepath, index=True)
        print(f"Data saved to {filepath}")

        print("Data fetch successful.")
        return data
    except Exception as e:
        print(f"Error fetching data: {e}")
        return pd.DataFrame()


def compute_signals(data: pd.DataFrame, window: int = 20, num_std: float = 2.0) -> pd.DataFrame:
    """
    Compute moving average, Bollinger bands, and trading signals.
    """
    data = data.copy()
    data["SMA"] = data["Close"].rolling(window=window).mean()
    data["STD"] = data["Close"].rolling(window=window).std()
    data["Upper"] = data["SMA"] + num_std * data["STD"]
    data["Lower"] = data["SMA"] - num_std * data["STD"]

    data["Signal"] = 0
    data.loc[data["Close"] < data["Lower"], "Signal"] = 1   # Buy
    data.loc[data["Close"] > data["Upper"], "Signal"] = -1  # Sell
    return data


def backtest(data: pd.DataFrame, initial_capital: float = 10000) -> pd.DataFrame:
    """
    Backtest the mean reversion strategy with 1-share trades.
    """
    data = data.copy()
    position = 0
    cash = initial_capital
    portfolio_values = []

    for i in range(len(data)):
        price = data["Close"].iloc[i]
        signal = data["Signal"].iloc[i]

        if signal == 1 and cash >= price:  # Buy one share
            position += 1
            cash -= price
        elif signal == -1 and position > 0:  # Sell one share
            position -= 1
            cash += price

        portfolio_values.append(cash + position * price)

    data["Portfolio"] = portfolio_values
    return data


def plot_results(data: pd.DataFrame, symbol: str):
    """
    Plot stock price with Bollinger bands and portfolio performance.
    """
    plt.figure(figsize=(14, 7))

    # Price chart with Bollinger bands
    plt.subplot(2, 1, 1)
    plt.plot(data.index, data["Close"], label="Close Price", color="blue")
    plt.plot(data.index, data["SMA"], label="SMA", color="orange")
    plt.plot(data.index, data["Upper"], label="Upper Band", linestyle="--", color="green")
    plt.plot(data.index, data["Lower"], label="Lower Band", linestyle="--", color="red")
    plt.title(f"{symbol} Price with Bollinger Bands")
    plt.legend()

    # Portfolio value
    plt.subplot(2, 1, 2)
    plt.plot(data.index, data["Portfolio"], label="Portfolio Value", color="purple")
    plt.title("Portfolio Value Over Time")
    plt.legend()

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    symbol = "AAPL"
    start_date = "2020-01-01"
    end_date = "2024-01-01"

    df = fetch_data(symbol, start_date, end_date)

    if not df.empty:
        df = compute_signals(df)
        df = backtest(df)
        plot_results(df, symbol)
