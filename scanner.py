import yfinance as yf
import pandas as pd
import json
from datetime import datetime

stocks = [
    "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "ICICIBANK.NS", "INFY.NS",
    "SBIN.NS", "BHARTIARTL.NS", "ITC.NS", "LT.NS", "HINDUNILVR.NS",
    "TATAMOTORS.NS", "AXISBANK.NS", "SUNPHARMA.NS", "MARUTI.NS", "TITAN.NS",
    "BAJFINANCE.NS", "NTPC.NS", "ONGC.NS", "ADANIENT.NS", "WIPRO.NS"
]

results = []

print("Scanning NSE stocks...")
for symbol in stocks:
    try:
        df = yf.download(symbol, period="1y", interval="1d", progress=False)
        if df.empty or len(df) < 200:
            continue

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        # Pure Pandas se EMA, RSI aur Volume Average calculate karein
        df['EMA_20'] = df['Close'].ewm(span=20, adjust=False).mean()
        df['EMA_50'] = df['Close'].ewm(span=50, adjust=False).mean()
        df['EMA_200'] = df['Close'].ewm(span=200, adjust=False).mean()

        delta = df['Close'].diff()
        gain = delta.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
        loss = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))

        df['VOL_AVG_20'] = df['Volume'].rolling(20).mean()

        latest = df.iloc[-1]
        prev = df.iloc[-2]

        change_pct = ((latest['Close'] - prev['Close']) / prev['Close']) * 100
        vol_ratio = latest['Volume'] / latest['VOL_AVG_20'] if latest['VOL_AVG_20'] > 0 else 0
        high_52w = df['High'].max()
        dist_52w = ((high_52w - latest['Close']) / high_52w) * 100

        chart_data = []
        for idx, row in df.tail(60).iterrows():
            chart_data.append({
                "time": idx.strftime('%Y-%m-%d'),
                "open": round(float(row['Open']), 2),
                "high": round(float(row['High']), 2),
                "low": round(float(row['Low']), 2),
                "close": round(float(row['Close']), 2)
            })

        results.append({
            "symbol": symbol.replace(".NS", ""),
            "close": round(float(latest['Close']), 2),
            "change_pct": round(float(change_pct), 2),
            "rsi": round(float(latest['RSI']), 1),
            "ema_20": round(float(latest['EMA_20']), 2),
            "ema_50": round(float(latest['EMA_50']), 2),
            "ema_200": round(float(latest['EMA_200']), 2),
            "vol_ratio": round(float(vol_ratio), 2),
            "dist_52w": round(float(dist_52w), 1),
            "chart": chart_data
        })
    except Exception as e:
        print(f"Error in {symbol}: {e}")

output = {
    "updated_at": datetime.now().strftime("%d %b %Y, %I:%M %p"),
    "stocks": results
}

with open("stocks_data.json", "w") as f:
    json.dump(output, f)

print("Done! stocks_data.json created.")
