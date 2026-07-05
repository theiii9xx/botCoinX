"""Lớp AI local (Ollama). Xác nhận tín hiệu — KHÔNG tự sinh lệnh.
AI trả GO / NO-GO để lọc bớt tín hiệu nhiễu, không thay quản trị rủi ro.
"""
import json
import requests
import config as C


def confirm(symbol: str, sig: dict, df) -> dict:
    """Hỏi AI có nên vào lệnh không. Trả {'go': bool, 'note': str}."""
    if not C.AI_ENABLED:
        return {"go": True, "note": "AI tắt"}

    last = df.iloc[-1]
    prompt = (
        "Bạn là chuyên gia phân tích forex. Dựa trên dữ liệu, chỉ trả JSON "
        '{"go": true/false, "note": "ngắn gọn"}. '
        f"Cặp: {symbol}. Tín hiệu hệ thống: {sig['side']} ({sig['reason']}). "
        f"Giá close={last['close']:.5f}, RSI={last.get('rsi', float('nan')):.1f}. "
        "go=true nếu tín hiệu hợp lý, false nếu rủi ro cao (đi ngang, tin mạnh, quá mua/bán)."
    )
    try:
        r = requests.post(
            C.AI_URL,
            json={"model": C.AI_MODEL, "prompt": prompt, "stream": False, "format": "json"},
            timeout=60,
        )
        raw = r.json().get("response", "{}")
        data = json.loads(raw)
        return {"go": bool(data.get("go", True)), "note": str(data.get("note", ""))[:120]}
    except Exception as e:
        # AI lỗi -> không chặn giao dịch nếu bạn muốn an toàn hãy đổi thành go:False
        print("[AI] lỗi:", e)
        return {"go": True, "note": "AI lỗi, bỏ qua xác nhận"}
