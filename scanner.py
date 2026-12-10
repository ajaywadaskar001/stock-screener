import yfinance as yf
import pandas as pd
import numpy as np
import json
from datetime import datetime

# Top 100+ Liquid NSE Stocks (Nifty 50 + Next 50 + Momentum Midcaps) with Sectors
STOCK_SECTORS = {
    "RELIANCE.NS": "Energy", "TCS.NS": "IT", "HDFCBANK.NS": "Banking", "ICICIBANK.NS": "Banking",
    "INFY.NS": "IT", "SBIN.NS": "Banking", "BHARTIARTL.NS": "Telecom", "ITC.NS": "FMCG",
    "LT.NS": "Infra", "HINDUNILVR.NS": "FMCG", "TATAMOTORS.NS": "Auto", "AXISBANK.NS": "Banking",
    "SUNPHARMA.NS": "Pharma", "MARUTI.NS": "Auto", "TITAN.NS": "Consumer", "BAJFINANCE.NS": "Finance",
    "NTPC.NS": "Power", "ONGC.NS": "Energy", "ADANIENT.NS": "Conglomerate", "WIPRO.NS": "IT",
    "M&M.NS": "Auto", "KOTAKBANK.NS": "Banking", "ULTRACEMCO.NS": "Cement", "ADANIPORTS.NS": "Infra",
    "POWERGRID.NS": "Power", "COALINDIA.NS": "Metals", "TATASTEEL.NS": "Metals", "JSWSTEEL.NS": "Metals",
    "BAJAJFINSV.NS": "Finance", "HCLTECH.NS": "IT", "TECHM.NS": "IT", "ASIANPAINT.NS": "Consumer",
    "DRREDDY.NS": "Pharma", "CIPLA.NS": "Pharma", "APOLLOHOSP.NS": "Healthcare", "DIVISLAB.NS": "Pharma",
    "EICHERMOT.NS": "Auto", "BAJAJ-AUTO.NS": "Auto", "HEROMOTOCO.NS": "Auto", "GRASIM.NS": "Cement",
    "HINDALCO.NS": "Metals", "INDUSINDBK.NS": "Banking", "NESTLEIND.NS": "FMCG", "BRITANNIA.NS": "FMCG",
    "TATACONSUM.NS": "FMCG", "BPCL.NS": "Energy", "IOC.NS": "Energy", "GAIL.NS": "Energy",
    "HAL.NS": "Defence", "BEL.NS": "Defence", "MAZDOCK.NS": "Defence", "BDL.NS": "Defence",
    "TRENT.NS": "Retail", "ZOMATO.NS": "Tech", "DMART.NS": "Retail", "DLF.NS": "Realty",
    "GODREJPROP.NS": "Realty", "LODHA.NS": "Realty", "OBEROIRLTY.NS": "Realty", "CHOLAFIN.NS": "Finance",
    "SHRIRAMFIN.NS": "Finance", "MUTHOOTFIN.NS": "Finance", "PFC.NS": "Finance", "RECLTD.NS": "Finance",
    "IRCTC.NS": "Travel", "INDIGO.NS": "Aviation", "HAVELLS.NS": "Consumer", "POLYCAB.NS": "Capital Goods",
    "SIEMENS.NS": "Capital Goods", "ABB.NS": "Capital Goods", "CGPOWER.NS": "Capital Goods",
    "BHEL.NS": "Capital Goods", "CUMMINSIND.NS": "Capital Goods", "THERMAX.NS": "Capital Goods",
    "VBL.NS": "FMCG", "UBL.NS": "FMCG", "UNITDSPR.NS": "FMCG", "PIDILITIND.NS": "Chemicals",
    "SRF.NS": "Chemicals", "PIIND.NS": "Chemicals", "DEEPAKNTR.NS": "Chemicals", "NAVINFLUOR.NS": "Chemicals",
    "PERSISTENT.NS": "IT", "COFORGE.NS": "IT", "MPHASIS.NS": "IT", "LTTS.NS": "IT",
    "LTIM.NS": "IT", "KPITTECH.NS": "IT", "TATAELXSI.NS": "IT", "DIXON.NS": "Electronics",
    "AMBER.NS": "Electronics", "KAYNES.NS": "Electronics", "SUZLON.NS": "Power", "TATAPOWER.NS": "Power",
    "NHPC.NS": "Power", "SJVN.NS": "Power", "ADANIPOWER.NS": "Power", "JINDALSTEL.NS": "Metals",
    "VEDL.NS": "Metals", "SAIL.NS": "Metals", "NMDC.NS": "Metals", "BANKBARODA.NS": "Banking",
    "PNB.NS": "Banking", "CANBK.NS": "Banking", "UNIONBANK.NS": "Banking", "FEDERALBNK.NS": "Banking",
    "IDFCFIRSTB.NS": "Banking", "AUBANK.NS": "Banking", "LUPIN.NS": "Pharma", "AUROPHARMA.NS": "Pharma",
    "TORNTPHARM.NS": "Pharma", "ALKEM.NS": "Pharma", "ZYDUSLIFE.NS": "Pharma", "MAXHEALTH.NS": "Healthcare"
}

print("Downloading benchmark Nifty 50 data...")
nifty_df = yf.download("^NSEI", period="1y", interval="1d", progress=False)
if isinstance(nifty_df.columns, pd.MultiIndex):
    nifty_df.columns = nifty_df.columns.get_level_values(0)

nifty_ret_3m = (nifty_df['Close'].iloc[-1] / nifty_df['Close'].iloc[-63] - 1) if len(nifty_df) > 63 else 0
nifty_ret_6m = (nifty_df['Close'].iloc[-1] / nifty_df['Close'].iloc[-126] - 1) if len(nifty_df) > 126 else 0

symbols = list(STOCK_SECTORS.keys())
print(f"Downloading batch data for {len(symbols)} stocks...")
data = yf.download(symbols, period="1y", interval="1d", group_by="ticker", progress=False, threads=True)

raw_results = []

for symbol in symbols:
    try:
        df = data[symbol].dropna(how="all")
        if df.empty or len(df) < 200:
            continue

        close = df['Close']
        high = df['High']
        low = df['Low']
        open_p = df['Open']
        vol = df['Volume']

        # Indicators
        ema20 = close.ewm(span=20, adjust=False).mean()
        ema50 = close.ewm(span=50, adjust=False).mean()
        ema200 = close.ewm(span=200, adjust=False).mean()

        delta = close.diff()
        gain = delta.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
        loss = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
        rsi = 100 - (100 / (1 + (gain / loss)))

        vol_avg20 = vol.rolling(20).mean()

        c0, c1 = float(close.iloc[-1]), float(close.iloc[-2])
        h0, h1 = float(high.iloc[-1]), float(high.iloc[-2])
        l0, l1 = float(low.iloc[-1]), float(low.iloc[-2])
        v0 = float(vol.iloc[-1])
        v_avg = float(vol_avg20.iloc[-1])

        e20, e50, e200 = float(ema20.iloc[-1]), float(ema50.iloc[-1]), float(ema200.iloc[-1])
        e200_prev20 = float(ema200.iloc[-20])
        r0 = float(rsi.iloc[-1])

        change_pct = ((c0 - c1) / c1) * 100
        vol_ratio = (v0 / v_avg) if v_avg > 0 else 0
        high_52w = float(high.max())
        dist_52w = ((high_52w - c0) / high_52w) * 100

        # Relative Strength Raw Score vs Nifty
        ret_3m = (c0 / float(close.iloc[-63]) - 1)
        ret_6m = (c0 / float(close.iloc[-126]) - 1)
        rs_raw = 0.6 * (ret_3m - nifty_ret_3m) + 0.4 * (ret_6m - nifty_ret_6m)

        # Swing Setups (ScreeningMantis style)
        stage2 = bool(c0 > e50 > e200 and e200 > e200_prev20 and dist_52w <= 25)
        inside_bar = bool(h0 < h1 and l0 > l1)
        # Tight range: last 5 days high-low spread <= 5%
        range_5d = ((float(high.tail(5).max()) - float(low.tail(5).min())) / c0) * 100
        tight_vcp = bool(range_5d <= 5.5 and c0 > e50)

        # Pocket Pivot: Up day & volume > max down-day volume of last 10 days
        last10 = df.tail(11).iloc[:-1]
        down_vols = last10[last10['Close'] < last10['Open']]['Volume']
        max_down_vol = float(down_vols.max()) if len(down_vols) > 0 else 0
        pocket_pivot = bool(c0 > c1 and v0 > max_down_vol and max_down_vol > 0)

        # Chart data (last 90 candles with EMAs & Volume)
        chart_data = []
        sub = df.tail(90)
        sub_e20 = ema20.tail(90)
        sub_e50 = ema50.tail(90)
        sub_e200 = ema200.tail(90)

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
            "symbol": symbol.replace(".NS", ""),
            "sector": STOCK_SECTORS[symbol],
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
    except Exception as e:
        print(f"Error in {symbol}: {e}")

# Convert rs_raw into 1-99 percentile RS Rating
raw_results.sort(key=lambda x: x["rs_raw"])
total = len(raw_results)
for idx, item in enumerate(raw_results):
    item["rs_rating"] = max(1, min(99, int(((idx + 1) / total) * 99)))
    del item["rs_raw"]

# Default sort by RS Rating descending
raw_results.sort(key=lambda x: x["rs_rating"], reverse=True)

output = {
    "updated_at": datetime.now().strftime("%d %b %Y, %I:%M %p"),
    "total_stocks": len(raw_results),
    "stocks": raw_results
}

with open("stocks_data.json", "w") as f:
    json.dump(output, f)

print(f"Success! Saved {len(raw_results)} stocks to stocks_data.json")
