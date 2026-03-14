import numpy as np
import pandas as pd
import yfinance as yf

def rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(alpha=1/period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1/period, adjust=False).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)
    out = 100 - (100 / (1 + rs))
    return out

def fetch_price_data(ticker: str, period="1y") -> pd.DataFrame:
    df = yf.download(ticker, period=period, auto_adjust=True, progress=False)
    if df is None or df.empty:
        return pd.DataFrame()
    df = df.rename(columns=str.title)
    if "Close" not in df.columns:
        return pd.DataFrame()
    return df

def fetch_fundamentals(ticker: str) -> dict:
    t = yf.Ticker(ticker)
    info = getattr(t, "info", {}) or {}

    pe = info.get("trailingPE", np.nan)
    de = info.get("debtToEquity", np.nan)
    div = info.get("dividendYield", np.nan)
    sector = info.get("sector", "Unknown")

    if pd.notna(div):
        div = float(div) * 100.0

    return {
        "pe_ratio": pe,
        "debt_equity": de,
        "dividend_yield": div,
        "sector": sector
    }

def score_stock(row: pd.Series) -> tuple[int, str]:
    score = 0

    price = row["price"]
    ma50 = row["ma_50"]
    ma200 = row["ma_200"]
    pe = row["pe_ratio"]
    de = row["debt_equity"]
    dy = row["dividend_yield"]
    rsi14 = row["rsi_14"]
    vol = row["volume"]
    avg_vol = row["avg_volume_20"]

    if pd.notna(ma50) and pd.notna(ma200):
        if price > ma50 and price > ma200:
            score += 2
        elif price < ma50 and price < ma200:
            score -= 2
        if ma50 > ma200:
            score += 1

    if pd.notna(pe):
        if pe < 15:
            score += 2
        elif pe < 25:
            score += 1
        elif pe > 40:
            score -= 1

    if pd.notna(de):
        if de < 0.3:
            score += 2
        elif de < 0.7:
            score += 1
        elif de > 1.5:
            score -= 2

    if pd.notna(dy):
        if dy > 4.0:
            score += 2
        elif dy > 2.0:
            score += 1

    if pd.notna(rsi14):
        if rsi14 < 30:
            score += 1
        elif rsi14 > 70:
            score -= 1

    if pd.notna(vol) and pd.notna(avg_vol) and avg_vol > 0:
        if vol > avg_vol:
            score += 1

    if score >= 5:
        rating = "Strong Buy"
    elif score >= 2:
        rating = "Moderate Buy"
    elif score >= -1:
        rating = "Hold"
    else:
        rating = "Sell"

    return score, rating

def screen_tickers(tickers: list[str], period="1y") -> pd.DataFrame:
    rows = []

    for tk in tickers:
        df = fetch_price_data(tk, period=period)
        if df.empty:
            continue

        close = df["Close"].copy()
        vol = df["Volume"].copy() if "Volume" in df.columns else pd.Series(index=df.index, dtype=float)

        ma_50 = close.rolling(50).mean()
        ma_200 = close.rolling(200).mean()
        rsi_14 = rsi(close, 14)
        avg_vol_20 = vol.rolling(20).mean()

        last = df.index[-1]
        fundamentals = fetch_fundamentals(tk)

        row = {
            "symbol": tk,
            "date": last.date(),
            "price": float(close.loc[last]),
            "ma_50": float(ma_50.loc[last]) if pd.notna(ma_50.loc[last]) else np.nan,
            "ma_200": float(ma_200.loc[last]) if pd.notna(ma_200.loc[last]) else np.nan,
            "rsi_14": float(rsi_14.loc[last]) if pd.notna(rsi_14.loc[last]) else np.nan,
            "volume": float(vol.loc[last]) if last in vol.index and pd.notna(vol.loc[last]) else np.nan,
            "avg_volume_20": float(avg_vol_20.loc[last]) if pd.notna(avg_vol_20.loc[last]) else np.nan,
            **fundamentals
        }

        score, rating = score_stock(pd.Series(row))
        row["score"] = score
        row["rating"] = rating

        rows.append(row)

    out = pd.DataFrame(rows)
    if out.empty:
        return out

    cols = [
        "symbol", "sector", "rating", "score",
        "price", "ma_50", "ma_200", "rsi_14",
        "volume", "avg_volume_20",
        "pe_ratio", "debt_equity", "dividend_yield", "date"
    ]
    out = out.reindex(columns=[c for c in cols if c in out.columns])
    out = out.sort_values(["score", "symbol"], ascending=[False, True]).reset_index(drop=True)
    return out

def main():
    tickers = ["AAPL", "MSFT", "JNJ", "JPM", "NFLX", "XOM", "WMT", "PFE"]
    results = screen_tickers(tickers, period="1y")

    if results.empty:
        print("No data returned. Check tickers or internet connection.")
        return

    print("\n=== SCREEN RESULTS (ALL) ===\n")
    print(results.to_string(index=False))

    sector = input("\nOptional: type a sector to filter (or press Enter to skip): ").strip()
    if sector:
        filtered = results[results["sector"].fillna("Unknown").str.lower() == sector.lower()]
        print(f"\n=== SCREEN RESULTS (SECTOR = {sector}) ===\n")
        if filtered.empty:
            print("No matches.")
        else:
            print(filtered.to_string(index=False))

if __name__ == "__main__":
    main()
