"""Kết nối MT5: lấy dữ liệu nến, gửi/đóng lệnh, đọc tài khoản."""
import MetaTrader5 as mt5
import pandas as pd
import config as C

_TF = {
    "M5": mt5.TIMEFRAME_M5, "M15": mt5.TIMEFRAME_M15,
    "M30": mt5.TIMEFRAME_M30, "H1": mt5.TIMEFRAME_H1, "H4": mt5.TIMEFRAME_H4,
}


def connect() -> bool:
    """Khởi tạo kết nối tới terminal MT5."""
    kwargs = {}
    if C.MT5_PATH:
        kwargs["path"] = C.MT5_PATH
    if not mt5.initialize(**kwargs):
        print("[MT5] initialize thất bại:", mt5.last_error())
        return False
    if C.MT5_LOGIN:
        if not mt5.login(C.MT5_LOGIN, password=C.MT5_PASSWORD, server=C.MT5_SERVER):
            print("[MT5] login thất bại:", mt5.last_error())
            return False
    info = mt5.account_info()
    mode = "LIVE" if C.LIVE_TRADING else "DEMO/SIM"
    print(f"[MT5] Đã kết nối #{info.login} | {info.server} | balance={info.balance} | chế độ={mode}")
    return True


def get_candles(symbol: str, n: int = 200) -> pd.DataFrame:
    """Lấy n nến gần nhất -> DataFrame."""
    rates = mt5.copy_rates_from_pos(symbol, _TF[C.TIMEFRAME], 0, n)
    df = pd.DataFrame(rates)
    df["time"] = pd.to_datetime(df["time"], unit="s")
    return df


def account():
    return mt5.account_info()


def open_positions():
    pos = mt5.positions_get()
    return [p for p in (pos or []) if p.magic == C.MAGIC]


def has_position(symbol: str) -> bool:
    return any(p.symbol == symbol for p in open_positions())


def send_order(symbol: str, side: str, lots: float, sl: float, tp: float) -> bool:
    """Gửi lệnh market. side = 'buy' | 'sell'. Trả True nếu khớp."""
    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        print(f"[ORDER] không lấy được giá {symbol}")
        return False
    is_buy = side == "buy"
    price = tick.ask if is_buy else tick.bid
    req = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": lots,
        "type": mt5.ORDER_TYPE_BUY if is_buy else mt5.ORDER_TYPE_SELL,
        "price": price,
        "sl": sl,
        "tp": tp,
        "deviation": 20,
        "magic": C.MAGIC,
        "comment": "lunox-bot",
        "type_filling": mt5.ORDER_FILLING_IOC,
    }
    if not C.LIVE_TRADING:
        print(f"[SIM] (không gửi thật) {side.upper()} {lots} {symbol} @ {price} SL={sl} TP={tp}")
        return True
    res = mt5.order_send(req)
    ok = res.retcode == mt5.TRADE_RETCODE_DONE
    print(f"[ORDER] {side.upper()} {lots} {symbol} -> retcode={res.retcode} {'OK' if ok else res.comment}")
    return ok


def shutdown():
    mt5.shutdown()
