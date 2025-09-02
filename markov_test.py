from flask import Flask, jsonify, request
from flask_cors import CORS
import yfinance as yf
import pandas as pd

app = Flask(__name__)
CORS(app)  # Allow requests from frontend

# Fetch stock data
def fetch_data(ticker="GOOGL", period="60d", interval="1h"):
    try:
        data = yf.download(ticker, period=period, interval=interval, progress=False)
        if data.empty:
            return None
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = [col[0] if isinstance(col, tuple) else col for col in data.columns]
        return data
    except Exception:
        return None

# Calculate Bollinger Bands
def calculate_bollinger_bands(data, window=50, num_std=2):
    data = data.copy()
    data["SMA"] = data["Close"].rolling(window=window).mean()
    data["STD"] = data["Close"].rolling(window=window).std()
    data["Upper"] = data["SMA"] + (num_std * data["STD"])
    data["Lower"] = data["SMA"] - (num_std * data["STD"])
    return data

# Generate trade signal
def generate_trade_signal(data):
    if data is None or len(data) < 20:
        return {"signal": "Not enough data to generate signals."}

    latest = data.iloc[-1]
    close = latest["Close"]
    upper = latest["Upper"]
    lower = latest["Lower"]
    middle = latest["SMA"]

    if pd.isna(upper) or pd.isna(lower) or pd.isna(middle):
        return {"signal": "Insufficient data to calculate Bollinger Bands."}

    if close < lower:
        return {"signal": "BUY", "price": close, "lower_band": lower, "upper_band": upper, "target": middle}
    elif close > upper:
        return {"signal": "SELL", "price": close, "lower_band": lower, "upper_band": upper, "target": middle}
    else:
        return {"signal": "HOLD", "price": close, "lower_band": lower, "upper_band": upper, "target": middle}

# API route
@app.route("/trade-signal", methods=["GET"])
def trade_signal():
    ticker = request.args.get("ticker", "GOOGL")
    period = request.args.get("period", "60d")
    interval = request.args.get("interval", "1h")
    window = int(request.args.get("window", 50))

    data = fetch_data(ticker=ticker, period=period, interval=interval)
    if data is None:
        return jsonify({"error": "Could not fetch data."}), 400

    data = calculate_bollinger_bands(data, window=window)
    signal = generate_trade_signal(data)

    # Prepare historical data for chart
    history = []
    for i, row in data.iterrows():
        if pd.notna(row['Upper']):
            history.append({
                "time": i.strftime("%Y-%m-%d %H:%M"),
                "close": row["Close"],
                "upper": row["Upper"],
                "lower": row["Lower"],
                "sma": row["SMA"]
            })

    signal["history"] = history[-100:]  # last 100 points for chart
    return jsonify(signal)


# Run Flask app
if __name__ == "__main__":
    app.run(debug=True)
