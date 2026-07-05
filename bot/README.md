# Lunox Forex Bot (MT5 + AI local)

Bot forex tự động vào lệnh, dùng chiến lược thuần toán để vào lệnh và AI local
(Ollama/Qwen) để xác nhận tín hiệu. Ghi trạng thái ra `bot_status.json` cho dashboard.

## ⚠️ An toàn — đọc trước
- **Mặc định DEMO** (`LIVE_TRADING = False`). Chỉ bật `True` khi đã backtest + chạy demo ổn định.
- Mọi lệnh **luôn có Stop Loss**. Có giới hạn risk %, số lệnh, và **kill-switch lỗ ngày**.
- Forex đòn bẩy có thể mất sạch vốn. Tự chịu trách nhiệm. Bắt đầu bằng vốn nhỏ.

## Cài đặt (Windows)
```powershell
# 1) Python 64-bit + thư viện
pip install -r requirements.txt

# 2) Cài & mở MetaTrader 5 (đăng nhập tài khoản DEMO của broker)

# 3) Chạy AI local (đã cài Ollama)
ollama pull qwen2.5-coder:7b
ollama serve   # nếu chưa chạy nền
```

## Cấu hình
Mở `config.py`, điền `MT5_LOGIN / MT5_PASSWORD / MT5_SERVER` (tài khoản DEMO),
chọn `SYMBOLS`, `TIMEFRAME`, mức `RISK_PERCENT`. Để `LIVE_TRADING = False` khi test.

## Chạy
```powershell
cd bot
python main.py
```
Ctrl+C để dừng. Trạng thái ghi liên tục vào `bot/bot_status.json`.

## Cấu trúc
| File | Vai trò |
|---|---|
| `config.py` | Toàn bộ cài đặt (sửa ở đây) |
| `mt5_client.py` | Kết nối MT5, lấy nến, gửi/đóng lệnh |
| `strategy.py` | Chiến lược tín hiệu (EMA cross + RSI + ATR) |
| `ai_analyst.py` | AI local xác nhận GO/NO-GO |
| `risk.py` | Tính lot theo % vốn, SL/TP, giới hạn |
| `main.py` | Vòng lặp chính + xuất JSON |

## Nối vào dashboard Lunox
Frontend đọc `bot/bot_status.json` để hiển thị balance, lệnh mở, sự kiện.
Ví dụ JS: `fetch('bot/bot_status.json').then(r => r.json())` rồi cập nhật UI.

## Lộ trình khuyến nghị
1. Backtest chiến lược trên dữ liệu lịch sử.
2. Chạy DEMO 2–4 tuần, theo dõi win rate & drawdown.
3. Chỉnh risk & chiến lược. Chỉ live khi ổn định, vốn nhỏ.
