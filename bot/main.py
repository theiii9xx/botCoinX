"""Vòng lặp chính của bot.

Chế độ 1 (AI_MODE="analyst"): DeepSeek phân tích -> quyết định buy/sell/hold + confidence
  Luồng: lấy nến -> AI phân tích -> confidence >= 70% -> check risk -> vào lệnh

Chế độ 2 (AI_MODE="confirm"): Strategy + AI xác nhận (mặc định cũ)
  Luồng: lấy nến -> tín hiệu (strategy) -> AI xác nhận -> check risk -> vào lệnh

Ghi trạng thái ra JSON cho dashboard Lunox.

Chạy:  python main.py
Dừng:  Ctrl+C
"""
import json
import time
import datetime as dt

import mt5_client as mt5c
import strategy
import ai_analyst
import ai_analyst_deepseek
import risk
import config as C

_start_balance = None


def check_command() -> bool:
    """Kiểm tra bot_command.json xem có lệnh dừng không. Trả True = tiếp tục chạy."""
    try:
        with open("bot_command.json", "r") as f:
            cmd = json.load(f)
            return cmd.get("status") != "stopped"
    except:
        return True  # nếu lỗi, cứ chạy tiếp


def daily_pl_percent() -> float:
    """% lãi/lỗ so với balance đầu phiên (đơn giản hóa)."""
    global _start_balance
    acc = mt5c.account()
    if acc is None:
        return 0.0
    if _start_balance is None:
        _start_balance = acc.balance
    equity = acc.equity
    return (equity - _start_balance) / _start_balance * 100 if _start_balance else 0.0


def write_status(state: dict):
    """Xuất JSON để frontend Lunox đọc (Cấu hình Bot / Lịch sử Trade)."""
    try:
        with open(C.STATUS_JSON, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("[STATUS] lỗi ghi file:", e)


def process(symbol: str, pl_pct: float, events: list):
    if mt5c.has_position(symbol):
        return  # đã có lệnh cho cặp này -> bỏ qua

    df = mt5c.get_candles(symbol, 200)

    # Chế độ 1: AI Analyst (DeepSeek phân tích rồi quyết định)
    if C.AI_MODE == "analyst":
        analysis = ai_analyst_deepseek.analyze(symbol, df)
        action = analysis["action"]
        confidence = analysis["confidence"]

        # HOLD hoặc confidence thấp -> bỏ qua
        if action == "hold" or confidence < C.AI_CONFIDENCE_THRESHOLD:
            if confidence >= 0 and action != "hold":
                events.append(
                    f"{symbol}: confidence thấp ({confidence}%) - {analysis['reason']}"
                )
            return

        # Kiểm tra risk
        ok, why = risk.can_trade(len(mt5c.open_positions()), pl_pct)
        if not ok:
            events.append(f"{symbol}: bỏ qua - {why}")
            return

        price = df.iloc[-1]["close"]
        sl, tp = risk.sl_tp(action, price)
        lots = risk.lot_size(symbol, price, sl)

        if mt5c.send_order(symbol, action, lots, round(sl, 5), round(tp, 5)):
            events.append(
                f"{symbol}: VÀO {action.upper()} {lots} lot (AI confidence {confidence}%) | {analysis['reason']}"
            )
        return

    # Chế độ 2: Strategy + AI xác nhận (cũ)
    sig = strategy.signal(df)
    if sig["side"] is None:
        return

    from strategy import rsi as _rsi
    df["rsi"] = _rsi(df["close"])
    ai = ai_analyst.confirm(symbol, sig, df)
    if not ai["go"]:
        events.append(f"{symbol}: AI từ chối ({ai['note']})")
        return

    # Kiểm tra risk
    ok, why = risk.can_trade(len(mt5c.open_positions()), pl_pct)
    if not ok:
        events.append(f"{symbol}: bỏ qua - {why}")
        return

    price = df.iloc[-1]["close"]
    sl, tp = risk.sl_tp(sig["side"], price)
    lots = risk.lot_size(symbol, price, sl)

    if mt5c.send_order(symbol, sig["side"], lots, round(sl, 5), round(tp, 5)):
        events.append(f"{symbol}: VÀO {sig['side'].upper()} {lots} lot | {sig['reason']} | AI: {ai['note']}")


def main():
    if not mt5c.connect():
        return
    print(f"[BOT] chạy | symbols={C.SYMBOLS} | TF={C.TIMEFRAME} | LIVE={C.LIVE_TRADING}")
    try:
        while True:
            # Kiểm tra lệnh dừng từ dashboard
            if not check_command():
                print("[BOT] Lệnh dừng từ dashboard")
                break

            events = []
            pl_pct = daily_pl_percent()

            # kill-switch lỗ ngày
            if pl_pct <= -abs(C.MAX_DAILY_LOSS_PERCENT):
                events.append(f"NGỪNG: lỗ ngày {pl_pct:.2f}% chạm giới hạn")
                print("[BOT]", events[-1])
                write_status(_snapshot(pl_pct, events, halted=True))
                break

            for sym in C.SYMBOLS:
                try:
                    process(sym, pl_pct, events)
                except Exception as e:
                    events.append(f"{sym}: lỗi {e}")

            snap = _snapshot(pl_pct, events, halted=False)
            write_status(snap)
            if events:
                for ev in events:
                    print("[BOT]", ev)
            time.sleep(C.LOOP_SECONDS)
    except KeyboardInterrupt:
        print("\n[BOT] dừng bởi người dùng")
    finally:
        mt5c.shutdown()


def _snapshot(pl_pct: float, events: list, halted: bool, running: bool = True) -> dict:
    acc = mt5c.account()
    pos = mt5c.open_positions()
    return {
        "updated": dt.datetime.now().isoformat(timespec="seconds"),
        "mode": "LIVE" if C.LIVE_TRADING else "DEMO",
        "running": running,
        "halted": halted,
        "balance": getattr(acc, "balance", None),
        "equity": getattr(acc, "equity", None),
        "daily_pl_percent": round(pl_pct, 2),
        "open_positions": [
            {"symbol": p.symbol, "type": "buy" if p.type == 0 else "sell",
             "volume": p.volume, "profit": p.profit} for p in pos
        ],
        "events": events[-10:],
    }


if __name__ == "__main__":
    main()
