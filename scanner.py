import yfinance as yf
import pandas as pd
import requests
import io
import os
import json
from datetime import datetime

KNOWN_SECTORS = {
    "RELIANCE": "Energy", "ONGC": "Energy", "BPCL": "Energy", "IOC": "Energy", "GAIL": "Energy", "HINDPETRO": "Energy", "OIL": "Energy", "PETRONET": "Energy", "MGL": "Energy", "IGL": "Energy", "GUJGASLTD": "Energy", "GSPL": "Energy", "MRPL": "Energy", "CHENNPETRO": "Energy", "CASTROLIND": "Energy",
    "TCS": "IT", "INFY": "IT", "WIPRO": "IT", "HCLTECH": "IT", "TECHM": "IT", "LTIM": "IT", "PERSISTENT": "IT", "COFORGE": "IT", "MPHASIS": "IT", "LTTS": "IT", "KPITTECH": "IT", "TATAELXSI": "IT", "OFSS": "IT", "CYIENT": "IT", "ZENSARTECH": "IT", "BSOFT": "IT", "SONATSOFTW": "IT", "HAPPSTMNDS": "IT", "TANLA": "IT", "INTELLECT": "IT", "NEWGEN": "IT", "MASTEK": "IT",
    "HDFCBANK": "Banking", "ICICIBANK": "Banking", "SBIN": "Banking", "AXISBANK": "Banking", "KOTAKBANK": "Banking", "INDUSINDBK": "Banking", "BANKBARODA": "Banking", "PNB": "Banking", "CANBK": "Banking", "UNIONBANK": "Banking", "INDIANB": "Banking", "FEDERALBNK": "Banking", "IDFCFIRSTB": "Banking", "AUBANK": "Banking", "YESBANK": "Banking", "BANDHANBNK": "Banking", "RBLBANK": "Banking", "KARURVYSYA": "Banking", "CUB": "Banking", "UCOBANK": "Banking", "CENTRALBK": "Banking", "IOB": "Banking", "MAHABANK": "Banking", "PSB": "Banking",
    "BAJFINANCE": "Finance", "BAJAJFINSV": "Finance", "CHOLAFIN": "Finance", "SHRIRAMFIN": "Finance", "MUTHOOTFIN": "Finance", "PFC": "Finance", "RECLTD": "Finance", "IRFC": "Finance", "JIOFIN": "Finance", "BSE": "Finance", "CDSL": "Finance", "MCX": "Finance", "ANGELONE": "Finance", "MOTILALOFS": "Finance", "ISEC": "Finance", "CAMS": "Finance", "KFINTECH": "Finance", "LICHSGFIN": "Finance", "M&MFIN": "Finance", "LTF": "Finance", "POONAWALLA": "Finance", "HUDCO": "Finance", "MANAPPURAM": "Finance", "SBICARD": "Finance", "HDFCLIFE": "Finance", "SBILIFE": "Finance", "ICICIGI": "Finance", "LICI": "Finance",
    "TATAMOTORS": "Auto", "MARUTI": "Auto", "M&M": "Auto", "EICHERMOT": "Auto", "BAJAJ-AUTO": "Auto", "HEROMOTOCO": "Auto", "TVSMOTOR": "Auto", "ASHOKLEY": "Auto", "ESCORTS": "Auto", "BHARATFORG": "Auto", "MOTHERSON": "Auto", "SONACOMS": "Auto", "BALKRISIND": "Auto", "MRF": "Auto", "APOLLOTYRE": "Auto", "CEATLTD": "Auto", "EXIDEIND": "Auto", "ARE&M": "Auto", "ENDURANCE": "Auto", "UNO-MINDA": "Auto",
    "SUNPHARMA": "Pharma", "DRREDDY": "Pharma", "CIPLA": "Pharma", "DIVISLAB": "Pharma", "LUPIN": "Pharma", "AUROPHARMA": "Pharma", "TORNTPHARM": "Pharma", "ALKEM": "Pharma", "ZYDUSLIFE": "Pharma", "BIOCON": "Pharma", "GLENMARK": "Pharma", "IPCALAB": "Pharma", "LAURUSLABS": "Pharma", "GRANULES": "Pharma", "NATCOPHARM": "Pharma", "ABBOTINDIA": "Pharma", "SANOFI": "Pharma", "GLAXO": "Pharma", "AJANTPHARM": "Pharma", "JBCHEPHARM": "Pharma", "MANKIND": "Pharma",
    "APOLLOHOSP": "Healthcare", "MAXHEALTH": "Healthcare", "FORTIS": "Healthcare", "MEDANTA": "Healthcare", "NH": "Healthcare", "ASTERDM": "Healthcare", "LALPATHLAB": "Healthcare", "METROPOLIS": "Healthcare", "SYNGENE": "Healthcare",
    "ITC": "FMCG", "HINDUNILVR": "FMCG", "NESTLEIND": "FMCG", "BRITANNIA": "FMCG", "TATACONSUM": "FMCG", "VBL": "FMCG", "UBL": "FMCG", "UNITDSPR": "FMCG", "DABUR": "FMCG", "MARICO": "FMCG", "GODREJCP": "FMCG", "COLPAL": "FMCG", "EMAMILTD": "FMCG", "RADICO": "FMCG", "BIKAJI": "FMCG", "PATANJALI": "FMCG",
    "NTPC": "Power", "POWERGRID": "Power", "SUZLON": "Power", "TATAPOWER": "Power", "NHPC": "Power", "SJVN": "Power", "ADANIPOWER": "Power", "TORNTPOWER": "Power", "JSWENERGY": "Power", "IREDA": "Power", "WAAREEENER": "Power", "PREMIERENE": "Power", "CESC": "Power", "INOXWIND": "Power", "NLCINDIA": "Power",
    "COALINDIA": "Metals", "TATASTEEL": "Metals", "JSWSTEEL": "Metals", "HINDALCO": "Metals", "JINDALSTEL": "Metals", "VEDL": "Metals", "SAIL": "Metals", "NMDC": "Metals", "NATIONALUM": "Metals", "HINDCOPPER": "Metals", "APLAPOLLO": "Metals", "JSL": "Metals", "WELCORP": "Metals", "RATNAMANI": "Metals",
    "HAL": "Defence", "BEL": "Defence", "MAZDOCK": "Defence", "BDL": "Defence", "COCHINSHIP": "Defence", "GRSE": "Defence", "PARAS": "Defence", "DATAPATTNS": "Defence", "MTARTECH": "Defence", "SOLARINDS": "Defence", "ASTRAZEN": "Defence", "ZENTEC": "Defence",
    "DLF": "Realty", "GODREJPROP": "Realty", "LODHA": "Realty", "OBEROIRLTY": "Realty", "PRESTIGE": "Realty", "PHOENIXLTD": "Realty", "BRIGADE": "Realty", "SOBHA": "Realty", "NBCC": "Realty", "ANANTRAJ": "Realty",
    "LT": "Infra", "ADANIPORTS": "Infra", "RVNL": "Infra", "IRCON": "Infra", "RAILTEL": "Infra", "RITES": "Infra", "TITAGARH": "Infra", "TEXRAIL": "Infra", "KEC": "Infra", "KALPATPOWR": "Infra", "NCC": "Infra", "PNCINFRA": "Infra", "IRB": "Infra", "GMRINFRA": "Infra", "CONCOR": "Infra",
    "POLYCAB": "Capital Goods", "KEI": "Capital Goods", "SIEMENS": "Capital Goods", "ABB": "Capital Goods", "CGPOWER": "Capital Goods", "BHEL": "Capital Goods", "CUMMINSIND": "Capital Goods", "THERMAX": "Capital Goods", "TRITURBINE": "Capital Goods", "ELGIEQUIP": "Capital Goods", "CARBORUNIV": "Capital Goods", "GRINDWELL": "Capital Goods", "AIAENG": "Capital Goods", "TIMKEN": "Capital Goods", "SCHAEFFLER": "Capital Goods", "SKFINDIA": "Capital Goods", "APARINDS": "Capital Goods",
    "PIDILITIND": "Chemicals", "SRF": "Chemicals", "PIIND": "Chemicals", "DEEPAKNTR": "Chemicals", "NAVINFLUOR": "Chemicals", "AARTIIND": "Chemicals", "ATUL": "Chemicals", "TATACHEM": "Chemicals", "FLUOROCHEM": "Chemicals", "CLEAN": "Chemicals", "FINEORG": "Chemicals", "VINATIORGA": "Chemicals", "ALKYLAMINE": "Chemicals", "BALAMINES": "Chemicals", "CHAMBLFERT": "Chemicals", "COROMANDEL": "Chemicals", "GNFC": "Chemicals", "GSFC": "Chemicals",
    "DIXON": "Electronics", "KAYNES": "Electronics", "AMBER": "Electronics", "PGEL": "Electronics", "SYRMA": "Electronics", "AVALON": "Electronics", "CENTUM": "Electronics",
    "TRENT": "Retail", "DMART": "Retail", "TITAN": "Consumer", "ASIANPAINT": "Consumer", "HAVELLS": "Consumer", "VOLTAS": "Consumer", "BLUESTARCO": "Consumer", "CROMPTON": "Consumer", "WHIRLPOOL": "Consumer", "BATAINDIA": "Consumer", "METROBRAND": "Consumer", "PAGEIND": "Consumer", "MANYAVAR": "Consumer", "KALYANKJIL": "Consumer", "SENCO": "Consumer",
    "ZOMATO": "Tech", "NYKAA": "Tech", "PAYTM": "Tech", "POLICYBZR": "Tech", "SWIGGY": "Tech", "NAUKRI": "Tech", "INDIAMART": "Tech", "AFFLE": "Tech", "ROUTE": "Tech", "MAPMYINDIA": "Tech",
    "ULTRACEMCO": "Cement", "GRASIM": "Cement", "AMBUJACEM": "Cement", "ACC": "Cement", "SHREECEM": "Cement", "DALBHARAT": "Cement", "JKCEMENT": "Cement", "RAMCOCEM": "Cement",
    "BHARTIARTL": "Telecom", "IDEA": "Telecom", "INDUSTOWER": "Telecom", "TATACOMM": "Telecom", "HFCL": "Telecom", "TEJASNET": "Telecom", "ITI": "Telecom",
    "INDIGO": "Aviation", "IRCTC": "Travel", "INDHOTEL": "Travel", "EIHOTEL": "Travel", "CHALET": "Travel", "LEMONTREE": "Travel", "DELHIVERY": "Logistics", "BLUEDART": "Logistics", "ALLCARGO": "Logistics",
    "ADANIENT": "Conglomerate"
}

def get_all_nse_symbols():
    url = "https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    try:
        res = requests.get(url, headers=headers, timeout=15)
        df = pd.read_csv(io.StringIO(res.text))
        series_col = ' SERIES' if ' SERIES' in df.columns else 'SERIES'
        eq_df = df[df[series_col].str.strip() == 'EQ']
        syms = [s.strip() for s in eq_df['SYMBOL'].dropna().unique()]
        print(f"Fetched {len(syms)} active EQ symbols from NSE!")
        return syms
    except Exception as e:
        print(f"NSE CSV fallback triggered: {e}")
        return list(KNOWN_SECTORS.keys())

def send_telegram_alert(summary_text):
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        return
    try:
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        requests.post(url, json={"chat_id": chat_id, "text": summary_text, "parse_mode": "HTML"}, timeout=10)
    except Exception as e:
        print(f"Telegram error: {e}")

print("Downloading benchmark Nifty 50...")
nifty_df = yf.download("^NSEI", period="1y", interval="1d", progress=False)
if isinstance(nifty_df.columns, pd.MultiIndex):
    nifty_df.columns = nifty_df.columns.get_level_values(0)

nifty_close_map = {idx.strftime('%Y-%m-%d'): float(val) for idx, val in nifty_df['Close'].items()}
nifty_ret_3m = (nifty_df['Close'].iloc[-1] / nifty_df['Close'].iloc[-63] - 1) if len(nifty_df) > 63 else 0
nifty_ret_6m = (nifty_df['Close'].iloc[-1] / nifty_df['Close'].iloc[-126] - 1) if len(nifty_df) > 126 else 0

clean_symbols = get_all_nse_symbols()
yf_symbols = [s + ".NS" for s in clean_symbols]

raw_results = []
batch_size = 200

for start in range(0, len(yf_symbols), batch_size):
    batch = yf_symbols[start:start + batch_size]
    print(f"Processing batch {start + 1} to {min(start + batch_size, len(yf_symbols))}...")
    try:
        data = yf.download(batch, period="1y", interval="1d", group_by="ticker", progress=False, threads=True)
    except Exception:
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
            open_p = df['Open']
            vol = df['Volume']

            c0 = float(close.iloc[-1])
            v_avg20 = float(vol.rolling(20).mean().iloc[-1])

            if c0 < 10 or v_avg20 < 10000 or pd.isna(c0):
                continue

            ema20 = close.ewm(span=20, adjust=False).mean()
            ema50 = close.ewm(span=50, adjust=False).mean()
            ema200 = close.ewm(span=200, adjust=False).mean()

            delta = close.diff()
            gain = delta.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
            loss = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
            rsi = 100 - (100 / (1 + (gain / loss)))

            # ADR% (20-day Average Daily Range %)
            daily_range_pct = ((high - low) / close) * 100
            adr_pct = float(daily_range_pct.rolling(20).mean().iloc[-1])

            c1 = float(close.iloc[-2])
            o0 = float(open_p.iloc[-1])
            h0, h1 = float(high.iloc[-1]), float(high.iloc[-2])
            l0, l1 = float(low.iloc[-1]), float(low.iloc[-2])
            v0 = float(vol.iloc[-1])

            e20, e50, e200 = float(ema20.iloc[-1]), float(ema50.iloc[-1]), float(ema200.iloc[-1])
            e200_prev20 = float(ema200.iloc[-20]) if len(ema200) >= 20 else e200
            r0 = float(rsi.iloc[-1])

            change_pct = ((c0 - c1) / c1) * 100
            gap_pct = ((o0 - c1) / c1) * 100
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
            gap_up_vol = bool(gap_pct >= 1.5 and vol_ratio >= 1.5 and c0 >= o0)

            # Daily Chart (last 65 bars) + Normalized RS Line vs Nifty
            chart_d = []
            sub = df.tail(65)
            sub_e20, sub_e50, sub_e200 = ema20.tail(65), ema50.tail(65), ema200.tail(65)
            base_nifty = nifty_close_map.get(sub.index[0].strftime('%Y-%m-%d'), float(nifty_df['Close'].iloc[-65]))
            base_stock = float(sub['Close'].iloc[0])

            for i in range(len(sub)):
                idx = sub.index[i]
                dt_str = idx.strftime('%Y-%m-%d')
                row = sub.iloc[i]
                n_close = nifty_close_map.get(dt_str, base_nifty)
                # Normalized RS line scaled to stock price range for clean overlay
                rs_line_val = (float(row['Close']) / n_close) * (base_nifty / base_stock) * base_stock
                chart_d.append({
                    "time": dt_str,
                    "open": round(float(row['Open']), 2),
                    "high": round(float(row['High']), 2),
                    "low": round(float(row['Low']), 2),
                    "close": round(float(row['Close']), 2),
                    "volume": int(row['Volume']),
                    "e20": round(float(sub_e20.iloc[i]), 2),
                    "e50": round(float(sub_e50.iloc[i]), 2),
                    "e200": round(float(sub_e200.iloc[i]), 2),
                    "rs": round(rs_line_val, 2)
                })

            # Weekly Chart
            w_df = df.resample('W-FRI').agg({'Open': 'first', 'High': 'max', 'Low': 'min', 'Close': 'last', 'Volume': 'sum'}).dropna()
            w_e10 = w_df['Close'].ewm(span=10, adjust=False).mean()
            w_e30 = w_df['Close'].ewm(span=30, adjust=False).mean()
            chart_w = []
            for i in range(len(w_df)):
                idx = w_df.index[i]
                row = w_df.iloc[i]
                chart_w.append({
                    "time": idx.strftime('%Y-%m-%d'),
                    "open": round(float(row['Open']), 2),
                    "high": round(float(row['High']), 2),
                    "low": round(float(row['Low']), 2),
                    "close": round(float(row['Close']), 2),
                    "volume": int(row['Volume']),
                    "e20": round(float(w_e10.iloc[i]), 2),
                    "e50": round(float(w_e30.iloc[i]), 2),
                    "e200": round(float(w_e30.iloc[i]), 2),
                    "rs": round(float(row['Close']), 2)
                })

            raw_results.append({
                "symbol": clean_sym,
                "sector": KNOWN_SECTORS.get(clean_sym, "Broader Market"),
                "close": round(c0, 2),
                "change_pct": round(change_pct, 2),
                "gap_pct": round(gap_pct, 2),
                "adr_pct": round(adr_pct, 2),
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
                "gap_up_vol": gap_up_vol,
                "chart": chart_d,
                "chart_w": chart_w
            })
        except Exception:
            continue

raw_results.sort(key=lambda x: x["rs_raw"])
total = len(raw_results)
for idx, item in enumerate(raw_results):
    item["rs_rating"] = max(1, min(99, int(((idx + 1) / total) * 99)))
    del item["rs_raw"]

raw_results.sort(key=lambda x: x["rs_rating"], reverse=True)

advances = sum(1 for s in raw_results if s["change_pct"] > 0)
declines = sum(1 for s in raw_results if s["change_pct"] < 0)
above_50 = round((sum(1 for s in raw_results if s["close"] > s["ema_50"]) / total) * 100, 1) if total else 0
above_200 = round((sum(1 for s in raw_results if s["close"] > s["ema_200"]) / total) * 100, 1) if total else 0

output = {
    "updated_at": datetime.now().strftime("%d %b %Y, %I:%M %p"),
    "total_stocks": total,
    "breadth": {
        "advances": advances,
        "declines": declines,
        "above_50ema_pct": above_50,
        "above_200ema_pct": above_200
    },
    "stocks": raw_results
}

with open("stocks_data.json", "w") as f:
    json.dump(output, f)

top_breakouts = [s for s in raw_results if s["stage2"] and s["rs_rating"] >= 85 and s["vol_ratio"] >= 1.5][:8]
if top_breakouts:
    lines = [f"⚡ <b>MantisPro EOD Breakouts ({output['updated_at']})</b>",
             f"📊 Market Breadth: {above_50}% &gt; 50EMA | Adv: {advances} / Dec: {declines}\n"]
    for s in top_breakouts:
        lines.append(f"• <b>{s['symbol']}</b> ({s['sector']}) — ₹{s['close']} ({s['change_pct']:+}%) | RS: {s['rs_rating']} | ADR: {s['adr_pct']}%")
    send_telegram_alert("\n".join(lines))

print(f"Success! Saved {total} NSE stocks with RS Line, ADR%, and Market Breadth.")
