"""Cấu hình bot — SỬA Ở ĐÂY. Mặc định an toàn (DEMO, risk thấp)."""

# ── Tài khoản MT5 ──────────────────────────────────────────
# Điền từ broker của bạn. LUÔN test trên tài khoản DEMO trước.
MT5_LOGIN = 0                      # số tài khoản
MT5_PASSWORD = ""                  # mật khẩu
MT5_SERVER = ""                    # ví dụ: "Exness-MT5Trial"
# Đường dẫn terminal64.exe (để trống nếu MT5 đã mở sẵn)
MT5_PATH = r""                     # ví dụ: r"C:\Program Files\MetaTrader 5\terminal64.exe"

LIVE_TRADING = False               # False = DEMO/không gửi lệnh thật. Bật True là VÀO LỆNH THẬT.

# ── Giao dịch ──────────────────────────────────────────────
SYMBOLS = ["EURUSD", "XAUUSD"]     # cặp giao dịch
TIMEFRAME = "M15"                  # khung nến: M5, M15, M30, H1, H4
LOOP_SECONDS = 60                  # chu kỳ quét (giây)

# ── Quản trị rủi ro (KHÔNG bỏ qua) ─────────────────────────
RISK_PERCENT = 0.5                 # % vốn rủi ro mỗi lệnh (0.5 = 0.5%)
SL_ATR_MULT = 1.5                  # Stop Loss = ATR * hệ số
TP_ATR_MULT = 2.0                  # Take Profit = ATR * hệ số (RR ~1.33)
MAX_OPEN_POSITIONS = 2             # số lệnh mở tối đa cùng lúc
MAX_DAILY_LOSS_PERCENT = 3.0       # lỗ trong ngày vượt ngưỡng này -> ngừng bot
MAGIC = 777001                     # ID nhận diện lệnh của bot

# ── AI phân tích (Ollama local) ────────────────────────────
AI_ENABLED = True                  # dùng AI xác nhận tín hiệu
AI_URL = "http://localhost:11434/api/generate"
AI_MODEL = "qwen2.5-coder:7b"      # hoặc deepseek-r1:8b cho phân tích
AI_CONFIRM_REQUIRED = True         # True = AI phải đồng ý mới vào lệnh

# ── Xuất trạng thái cho dashboard Lunox ────────────────────
STATUS_JSON = "bot_status.json"    # dashboard đọc file này
