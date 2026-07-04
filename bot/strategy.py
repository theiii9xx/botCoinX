"""Chiến lược tín hiệu — thuần toán, xác định, chạy nhanh.
Mặc định: EMA cross + RSI lọc + ATR cho SL/TP. Sửa/ghép chiến lược của bạn ở đây.
"""
import pandas as pd


def ema(s: pd.Series, n: int) -> pd.Series:
    return s.ewm(span=n, adjust=False).mean()


def rsi(s: pd.Series, n: int = 14) -> pd.Series:
    d = s.diff()
    up = d.clip(lower=0).rolling(n).mean()
    dn = (-d.clip(upper=0)).rolling(n).mean()
    rs = up / dn.replace(0, 1e-9)
    return 100 - 100 / (1 + rs)


def atr(df: pd.DataFrame, n: int = 14) -> pd.Series:
    h, l, c = df["high"], df["low"], df["close"]
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    return tr.rolling(n).mean()


def signal(df: pd.DataFrame) -> dict:
    """Trả về dict: {'side': 'buy'|'sell'|None, 'atr': float, 'reason': str}."""
    df = df.copy()
    df["ema_fast"] = ema(df["close"], 9)
    df["ema_slow"] = ema(df["close"], 21)
    df["rsi"] = rsi(df["close"], 14)
    df["atr"] = atr(df, 14)

    prev, last = df.iloc[-2], df.iloc[-1]
    a = float(last["atr"])

    # EMA cắt lên + RSI chưa quá mua -> BUY
    cross_up = prev["ema_fast"] <= prev["ema_slow"] and last["ema_fast"] > last["ema_slow"]
    cross_dn = prev["ema_fast"] >= prev["ema_slow"] and last["ema_fast"] < last["ema_slow"]

    if cross_up and last["rsi"] < 70:
        return {"side": "buy", "atr": a, "reason": f"EMA9 cắt lên EMA21, RSI={last['rsi']:.0f}"}
    if cross_dn and last["rsi"] > 30:
        return {"side": "sell", "atr": a, "reason": f"EMA9 cắt xuống EMA21, RSI={last['rsi']:.0f}"}
    return {"side": None, "atr": a, "reason": "không có tín hiệu"}
