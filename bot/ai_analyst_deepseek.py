"""DeepSeek-R1 phân tích thị trường: đọc dữ liệu, quyết định buy/sell/hold + độ tin cậy."""
import json
import requests
import config as C


def analyze(symbol: str, df) -> dict:
    """
    Gọi DeepSeek phân tích thị trường.
    Trả: {"action": "buy"/"sell"/"hold", "confidence": 0-100, "reason": "..."}
    """
    if not C.AI_ENABLED:
        return {"action": "hold", "confidence": 0, "reason": "AI tắt"}

    last = df.iloc[-1]
    prev = df.iloc[-2] if len(df) > 1 else last

    # Tính chỉ báo nhanh
    from strategy import ema, rsi, atr
    ema9 = ema(df["close"], 9).iloc[-1]
    ema21 = ema(df["close"], 21).iloc[-1]
    rsi14 = rsi(df["close"], 14).iloc[-1]
    atr14 = atr(df, 14).iloc[-1]

    # Tín hiệu cơ bản
    ema_cross = ""
    if prev["close"] is not None and last["close"] is not None:
        ema9_prev = ema(df["close"].iloc[:-1], 9).iloc[-1] if len(df) > 1 else ema9
        ema21_prev = ema(df["close"].iloc[:-1], 21).iloc[-1] if len(df) > 1 else ema21
        if ema9_prev <= ema21_prev and ema9 > ema21:
            ema_cross = "EMA9 vừa cắt lên EMA21"
        elif ema9_prev >= ema21_prev and ema9 < ema21:
            ema_cross = "EMA9 vừa cắt xuống EMA21"

    # Lệnh cho AI
    prompt = f"""Bạn là chuyên gia phân tích forex chuyên nghiệp. Dựa trên dữ liệu thị trường dưới đây,
quyết định **MỘT** hành động: BUY, SELL hoặc HOLD.

**Cặp tiền:** {symbol}
**Giá hiện tại:** {last['close']:.5f}
**ATR 14:** {atr14:.5f}
**EMA 9:** {ema9:.5f}
**EMA 21:** {ema21:.5f}
**RSI 14:** {rsi14:.1f}
**Tín hiệu:** {ema_cross if ema_cross else "không có cross"}

**Đóng khung nến gần nhất:**
- Open: {last['open']:.5f}
- High: {last['high']:.5f}
- Low: {last['low']:.5f}
- Close: {last['close']:.5f}
- Volume: {last['tick_volume']}

**Yêu cầu:** Trả về JSON (CHÍNH XÁC):
{{
  "action": "buy" hoặc "sell" hoặc "hold",
  "confidence": số từ 0-100 (0=hoàn toàn không chắc, 100=chắc chắn),
  "reason": "giải thích ngắn gọn (1 dòng)"
}}

**Nguyên tắc:**
- Ưu tiên xu hướng đa khung (không chỉ nến hiện tại).
- RSI > 70 = quá mua (cảnh báo sell), RSI < 30 = quá bán (cảnh báo buy).
- EMA cross là tín hiệu mạnh.
- Nếu đi ngang (RSI 40-60, ATR nhỏ) → HOLD (đừng vào).
- Không bao giờ trả 100% confidence — ghi lại mức tin cậy thực tế.

Trả CHỈ JSON, không thêm chữ khác."""

    try:
        r = requests.post(
            C.AI_URL,
            json={
                "model": C.AI_ANALYST_MODEL,
                "prompt": prompt,
                "stream": False,
                "format": "json",
            },
            timeout=30,
        )
        if r.status_code != 200:
            return {"action": "hold", "confidence": 0, "reason": f"AI HTTP {r.status_code}"}

        raw = r.json().get("response", "{}")
        data = json.loads(raw)
        action = str(data.get("action", "hold")).lower()
        if action not in ["buy", "sell", "hold"]:
            action = "hold"
        confidence = int(data.get("confidence", 0))
        confidence = max(0, min(100, confidence))
        reason = str(data.get("reason", ""))[:200]
        return {"action": action, "confidence": confidence, "reason": reason}
    except Exception as e:
        return {"action": "hold", "confidence": 0, "reason": f"AI lỗi: {str(e)[:100]}"}
