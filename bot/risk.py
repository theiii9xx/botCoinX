"""Quản trị rủi ro: tính lot theo % vốn, SL/TP theo %, kiểm tra giới hạn."""
import MetaTrader5 as mt5
import config as C


def sl_tp(side: str, price: float, atr: float = None):
    """Tính giá SL và TP theo %. SL = 1% cách entry, TP = 2% cách entry."""
    sl_dist = price * (C.SL_PERCENT / 100)
    tp_dist = price * (C.TP_PERCENT / 100)

    if side == "buy":
        return price - sl_dist, price + tp_dist
    return price + sl_dist, price - tp_dist


def lot_size(symbol: str, price: float, sl: float) -> float:
    """Lot sao cho lỗ tối đa = RISK_PERCENT của balance nếu chạm SL."""
    info = mt5.symbol_info(symbol)
    acc = mt5.account_info()
    if info is None or acc is None:
        return info.volume_min if info else 0.01

    risk_money = acc.balance * (C.RISK_PERCENT / 100)
    sl_dist = abs(price - sl)
    # giá trị 1 tick trên 1 lot
    tick_val = info.trade_tick_value
    tick_size = info.trade_tick_size or info.point
    ticks = sl_dist / tick_size if tick_size else 0
    loss_per_lot = ticks * tick_val
    if loss_per_lot <= 0:
        return info.volume_min

    lots = risk_money / loss_per_lot
    # làm tròn theo bước lot của broker
    step = info.volume_step or 0.01
    lots = max(info.volume_min, min(info.volume_max, round(lots / step) * step))
    return round(lots, 2)


def can_trade(open_count: int, daily_pl_percent: float) -> tuple[bool, str]:
    """Kiểm tra giới hạn trước khi vào lệnh mới."""
    if open_count >= C.MAX_OPEN_POSITIONS:
        return False, f"đã đủ {open_count} lệnh mở"
    if daily_pl_percent <= -abs(C.MAX_DAILY_LOSS_PERCENT):
        return False, f"chạm giới hạn lỗ ngày {daily_pl_percent:.2f}% -> NGỪNG"
    return True, "ok"
