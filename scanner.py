import yfinance as yf
import pandas as pd
import requests
import io
import json
from datetime import datetime

# Known Sector Map (Baaki sabhi NSE stocks automatic 'NSE Equity' me aayenge)
KNOWN_SECTORS = {
    "RELIANCE": "Energy", "TCS": "IT", "HDFCBANK": "Banking", "ICICIBANK": "Banking",
    "INFY": "IT", "SBIN": "Banking", "BHARTIARTL": "Telecom", "ITC": "FMCG",
    "LT": "Infra", "HINDUNILVR": "FMCG", "TATAMOTORS": "Auto", "AXISBANK": "Banking",
    "SUNPHARMA": "Pharma", "MARUTI": "Auto", "TITAN": "Consumer", "BAJFINANCE": "Finance",
    "NTPC": "Power", "ONGC": "Energy", "ADANIENT": "Conglomerate", "WIPRO": "IT",
    "M&M": "Auto", "KOTAKBANK": "Banking", "ULTRACEMCO": "Cement", "ADANIPORTS": "Infra",
    "POWERGRID": "Power", "COALINDIA": "Metals", "TATASTEEL": "Metals", "JSWSTEEL": "Metals",
    "BAJAJFINSV": "Finance", "HCLTECH": "IT", "TECHM": "IT", "ASIANPAINT": "Consumer",
    "DRREDDY": "Pharma", "CIPLA": "Pharma", "APOLLOHOSP": "Healthcare", "DIVISLAB": "Pharma",
    "EICHERMOT": "Auto", "BAJAJ-AUTO": "Auto", "HEROMOTOCO": "Auto", "GRASIM": "Cement",
    "HINDALCO": "Metals", "INDUSINDBK": "Banking", "NESTLEIND": "FMCG", "BRITANNIA": "FMCG",
    "TATACONSUM": "FMCG", "BPCL": "Energy", "IOC": "Energy", "GAIL": "Energy",
    "HAL": "Defence", "BEL": "Defence", "MAZDOCK": "Defence", "BDL": "Defence",
    "COCHINSHIP": "Defence", "GRSE": "Defence", "PARAS": "Defence", "DATAPATTNS": "Defence",
    "TRENT": "Retail", "ZOMATO": "Tech", "DMART": "Retail", "NYKAA": "Tech", "PAYTM": "Tech",
    "POLICYBZR": "Tech", "SWIGGY": "Tech", "DLF": "Realty", "GODREJPROP": "Realty",
    "LODHA": "Realty", "OBEROIRLTY": "Realty", "PRESTIGE": "Realty", "PHOENIXLTD": "Realty",
    "CHOLAFIN": "Finance", "SHRIRAMFIN": "Finance", "MUTHOOTFIN": "Finance", "PFC": "Finance",
    "RECLTD": "Finance", "IRFC": "Finance", "JIOFIN": "Finance", "BSE": "Finance", "CDSL": "Finance",
    "MCX": "Finance", "ANGELONE": "Finance", "IRCTC": "Travel", "INDIGO": "Aviation",
    "HAVELLS": "Consumer", "POLYCAB": "Capital Goods", "KEI": "Capital Goods",
    "SIEMENS": "Capital Goods", "ABB": "Capital Goods", "CGPOWER": "Capital Goods",
    "BHEL": "Capital Goods", "CUMMINSIND": "Capital Goods", "THERMAX": "Capital Goods",
    "SUZLON": "Power", "TATAPOWER": "Power", "NHPC": "Power", "SJVN": "Power",
    "ADANIPOWER": "Power", "TORNTPOWER": "Power", "JSWENERGY": "Power", "IREDA": "Power",
    "WAAREEENER": "Power", "PREMIERENE": "Power", "DIXON": "Electronics", "KAYNES": "Electronics",
    "AMBER": "Electronics", "PGEL": "Electronics", "PERSISTENT": "IT", "COFORGE": "IT",
    "MPHASIS": "IT", "LTTS": "IT", "LTIM": "IT", "KPITTECH": "IT", "TATAELXSI": "IT",
    "VBL": "FMCG", "PIDILITIND": "Chemicals", "SRF": "Chemicals", "PIIND": "Chemicals",
    "DEEPAKNTR": "Chemicals", "NAVINFLUOR": "Chemicals", "VEDL": "Metals", "SAIL": "Metals",
    "NMDC": "Metals", "NATIONALUM": "Metals", "HINDCOPPER": "Metals", "BANKBARODA": "Banking",
    "PNB": "Banking", "CANBK": "Banking", "UNIONBANK": "Banking", "INDIANB": "Banking",
    "FEDERALBNK": "Banking", "IDFCFIRSTB": "Banking", "AUBANK": "Banking", "YESBANK": "Banking"
}

def get_all_nse_symbols():
    url = "https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    try:
        res = requests.get(url, headers=headers, timeout=15)
        df = pd.read_csv(io.StringIO(res.text))
        # Sirf EQ (Equity) series ke active stocks lein
        eq_df = df[df[' SERIES'].str.strip() == 'EQ'] if ' SERIES' in df.columns else df[df['SERIES'].str.strip() == 'EQ']
        syms = [s.strip() for s in eq_df['SYMBOL'].dropna().unique()]
        print(f"Fetched {len(syms)} active EQ symbols from NSE!")
        return syms
    except Exception as e:
        print(f"NSE CSV fallback triggered: {e}")
        return list(KNOWN_SECTORS.keys())

print("Downloading benchmark Nifty 50...")
nifty_df = yf.download("^NSEI", period="1y", interval="1d", progress=False)
if isinstance(nifty_df.columns, pd.MultiIndex):
    nifty_df.columns = nifty_df.columns.get_level_values(0)

nifty_ret_3m = (nifty_df['Close'].iloc[-1] / nifty_df['Close'].iloc[-63] - 1) if len(nifty_df) > 63 else 0
nifty_ret_6m = (nifty_df['Close'].iloc[-1] / nifty_df['Close'].iloc[-126] - 1) if len(nifty_df) > 126 else 0

clean_symbols = get_all_nse_symbols()
yf_symbols = [s + ".NS" for s in clean_symbols]

raw_results = []
batch_size = 200  # Batch me download karne se rate-limit nahi lagta

for start in range(0, len(yf_symbols), batch_size):
    batch = yf_symbols[start:start + batch_size]
    print(f"Processing batch {start + 1} to {min(start + batch_size, len(yf_symbols))}...")
    try:
        data = yf.download(batch, period="1y", interval="1d", group_by="ticker", progress=False, threads=True)
    except Exception as e:
        print(f"Batch download error: {e}")
        continue

    for yf_sym in batch:
        clean_sym = yf_sym.replace(".NS", "")
        try:
            if yf_sym not in data.columns.get_level_values(0):
                continue
            df = data[yf_sym].dropna(how="all")
            if df.empty or len(df) < 130:
                continue

            close = df['Close']
            high = df['High']
            low = df['Low']
            vol = df['Volume']

            c0 = float(close.iloc[-1])
            v_avg20 = float(vol.rolling(20).mean().iloc[-1])

            # Illiquid / Penny filter: Price >= 10 aur Avg Volume >= 10,000
            if c0 < 10 or v_avg20 < 10000 or pd.isna(c0):
                continue

            ema20 = close.ewm(span=20, adjust=False).mean()
            ema50 = close.ewm(span=50, adjust=False).mean()
            ema200 = close.ewm(span=200, adjust=False).mean()

            delta = close.diff()
            gain = delta.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
            loss = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
            rsi = 100 - (100 / (1 + (gain / loss)))

            c1 = float(close.iloc[-2])
            h0, h1 = float(high.iloc[-1]), float(high.iloc[-2])
            l0, l1 = float(low.iloc[-1]), float(low.iloc[-2])
            v0 = float(vol.iloc[-1])

            e20, e50, e200 = float(ema20.iloc[-1]), float(ema50.iloc[-1]), float(ema200.iloc[-1])
            e200_prev20 = float(ema200.iloc[-20]) if len(ema200) >= 20 else e200
            r0 = float(rsi.iloc[-1])

            change_pct = ((c0 - c1) / c1) * 100
            vol_ratio = (v0 / v_avg20) if v_avg20 > 0 else 0
            high_52w = float(high.max())
            dist_52w = ((high_52w - c0) / high_52w) * 100

            ret_3m = (c0 / float(close.iloc[-63]) - 1)
            ret_6m = (c0 / float(close.iloc[-126]) - 1)
            rs_raw = 0.6 * (ret_3m - nifty_ret_3m) + 0.4 * (ret_6m - nifty_ret_6m)

            stage2 = bool(len(df) >= 200 and c0 > e50 > e200 and e200 > e200_prev20 and dist_52w <= 25)
            inside_bar = bool(h0 < h1 and l0 > l1)
            range_5d = ((float(high.tail(5).max()) - float(low.tail(5).min())) / c0) * 100
            tight_vcp = bool(range_5d <= 5.5 and c0 > e50)

            last10 = df.tail(11).iloc[:-1]
            down_vols = last10[last10['Close'] < last10['Open']]['Volume']
            max_down_vol = float(down_vols.max()) if len(down_vols) > 0 else 0
            pocket_pivot = bool(c0 > c1 and v0 > max_down_vol and max_down_vol > 0)

            # Last 75 candles for fast loading across 1500+ stocks
            chart_data = []
            sub = df.tail(75)
            sub_e20 = ema20.tail(75)
            sub_e50 = ema50.tail(75)
            sub_e200 = ema200.tail(75)

            for i in range(len(sub)):
                idx = sub.index[i]
                row = sub.iloc[i]
                chart_data.append({
                    "time": idx.strftime('%Y-%m-%d'),
                    "open": round(float(row['Open']), 2),
                    "high": round(float(row['High']), 2),
                    "low": round(float(row['Low']), 2),
                    "close": round(float(row['Close']), 2),
                    "volume": int(row['Volume']),
                    "e20": round(float(sub_e20.iloc[i]), 2),
                    "e50": round(float(sub_e50.iloc[i]), 2),
                    "e200": round(float(sub_e200.iloc[i]), 2)
                })

            raw_results.append({
                "symbol": clean_sym,
                "sector": KNOWN_SECTORS.get(clean_sym, "NSE Equity"),
                "close": round(c0, 2),
                "change_pct": round(change_pct, 2),
                "rsi": round(r0, 1),
                "ema_20": round(e20, 2),
                "ema_50": round(e50, 2),
                "ema_200": round(e200, 2),
                "vol_ratio": round(vol_ratio, 2),
                "dist_52w": round(dist_52w, 1),
                "rs_raw": rs_raw,
                "stage2": stage2,
                "inside_bar": inside_bar,
                "tight_vcp": tight_vcp,
                "pocket_pivot": pocket_pivot,
                "chart": chart_data
            })
        except Exception:
            continue

# 1-99 RS Rating across the ENTIRE NSE Market
raw_results.sort(key=lambda x: x["rs_raw"])
total = len(raw_results)
for idx, item in enumerate(raw_results):
    item["rs_rating"] = max(1, min(99, int(((idx + 1) / total) * 99)))
    del item["rs_raw"]

raw_results.sort(key=lambda x: x["rs_rating"], reverse=True)

output = {
    "updated_at": datetime.now().strftime("%d %b %Y, %I:%M %p"),
    "total_stocks": len(raw_results),
    "stocks": raw_results
}

with open("stocks_data.json", "w") as f:
    json.dump(output, f)

print(f"Success! Saved {len(raw_results)} NSE market stocks to stocks_data.json")
