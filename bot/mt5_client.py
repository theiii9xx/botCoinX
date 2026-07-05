"""Kết nối MT5: lấy dữ liệu nến, gửi/đóng lệnh, đọc tài khoản. Fallback SIM nếu MT5 không có."""
import pandas as pd
import numpy as np
import config as C
from datetime import datetime, timedelta

try:
    import MetaTrader5 as mt5
    HAS_MT5 = True
except ImportError:
    HAS_MT5 = False

_TF = {}
if HAS_MT5:
    _TF = {
        "M5": mt5.TIMEFRAME_M5, "M15": mt5.TIMEFRAME_M15,
        "M30": mt5.TIMEFRAME_M30, "H1": mt5.TIMEFRAME_H1, "H4": mt5.TIMEFRAME_H4,
    }

_sim_mode = False
_sim_balance = 10000.0
_sim_positions = []


def _gen_candles(symbol: str, n: int = 200) -> pd.DataFrame:
    """Tạo dữ liệu nến giả cho SIM mode."""
    now = datetime.now()
    times = [now - timedelta(minutes=15*i) for i in range(n)][::-1]

    # Giá base khác nhau per symbol
    base = {"EURUSD": 1.1000, "XAUUSD": 2050.0, "GBPUSD": 1.2700}.get(symbol, 100.0)

    # Random walk
    np.random.seed(hash(symbol) % 2**32)
    ret = np.random.randn(n) * 0.001
    price = base * np.exp(np.cumsum(ret))

    df = pd.DataFrame({
        "time": times,
        "open": price * (1 + np.random.randn(n)*0.0005),
        "high": price + abs(np.random.randn(n)*0.001*price),
        "low": price - abs(np.random.randn(n)*0.001*price),
        "close": price,
        "tick_volume": np.random.randint(100, 1000, n),
    })
    return df


def connect() -> bool:
    """Khởi tạo kết nối tới terminal MT5. Fallback SIM nếu MT5 không có."""
    global _sim_mode

    if not HAS_MT5:
        print("[MT5] MetaTrader5 không cài → SIM MODE")
        _sim_mode = True
        return True

    kwargs = {}
    if C.MT5_PATH:
        kwargs["path"] = C.MT5_PATH

    try:
        if not mt5.initialize(**kwargs):
            raise Exception(mt5.last_error())
        if C.MT5_LOGIN:
            if not mt5.login(C.MT5_LOGIN, password=C.MT5_PASSWORD, server=C.MT5_SERVER):
                raise Exception(mt5.last_error())
        info = mt5.account_info()
        mode = "LIVE" if C.LIVE_TRADING else "DEMO"
        print(f"[MT5] Đã kết nối #{info.login} | {info.server} | balance={info.balance} | chế độ={mode}")
        _sim_mode = False
        return True
    except Exception as e:
        print(f"[MT5] Kết nối thất bại: {e} → SIM MODE")
        _sim_mode = True
        return True


def get_candles(symbol: str, n: int = 200) -> pd.DataFrame:
    """Lấy n nến gần nhất -> DataFrame."""
    if _sim_mode:
        return _gen_candles(symbol, n)

    rates = mt5.copy_rates_from_pos(symbol, _TF[C.TIMEFRAME], 0, n)
    df = pd.DataFrame(rates)
    df["time"] = pd.to_datetime(df["time"], unit="s")
    return df


class SimAccount:
    def __init__(self):
        self.balance = 10000.0
        self.equity = 10000.0
        self.login = 999999
        self.server = "SIM"


def account():
    global _sim_balance
    if _sim_mode:
        return SimAccount()
    return mt5.account_info()


class SimPosition:
    def __init__(self, symbol, side, volume, entry_price):
        self.symbol = symbol
        self.type = 0 if side == "buy" else 1
        self.volume = volume
        self.price_open = entry_price
        self.profit = 0.0
        self.magic = C.MAGIC


def open_positions():
    if _sim_mode:
        return _sim_positions
    pos = mt5.positions_get()
    return [p for p in (pos or []) if p.magic == C.MAGIC]


def has_position(symbol: str) -> bool:
    return any(p.symbol == symbol for p in open_positions())


def send_order(symbol: str, side: str, lots: float, sl: float, tp: float) -> bool:
    """Gửi lệnh market. side = 'buy' | 'sell'. Trả True nếu khớp."""
    if _sim_mode:
        # SIM: tạo position giả
        df = get_candles(symbol, 10)
        price = df.iloc[-1]["close"]
        pos = SimPosition(symbol, side, lots, price)
        _sim_positions.append(pos)
        print(f"[SIM] {side.upper()} {lots} {symbol} @ {price:.5f} SL={sl:.5f} TP={tp:.5f}")
        return True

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
        print(f"[DEMO] (không gửi thật) {side.upper()} {lots} {symbol} @ {price} SL={sl} TP={tp}")
        return True
    res = mt5.order_send(req)
    ok = res.retcode == mt5.TRADE_RETCODE_DONE
    print(f"[ORDER] {side.upper()} {lots} {symbol} -> retcode={res.retcode} {'OK' if ok else res.comment}")
    return ok


def shutdown():
    if HAS_MT5 and not _sim_mode:
        mt5.shutdown()
