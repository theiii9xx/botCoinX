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
RISK_PERCENT = 2.0                 # % vốn rủi ro mỗi lệnh (2.0 = 2%)
SL_PERCENT = 2.0                   # Stop Loss = 2% cách giá entry
TP_PERCENT = 4.0                   # Take Profit = 4% cách giá entry (RR 1:2)
MAX_OPEN_POSITIONS = 2             # số lệnh mở tối đa cùng lúc
MAX_DAILY_LOSS_PERCENT = 3.0       # lỗ trong ngày vượt ngưỡng này -> ngừng bot
MAGIC = 777001                     # ID nhận diện lệnh của bot

# ── AI phân tích (Ollama local) ────────────────────────────
AI_ENABLED = True                  # dùng AI phân tích/xác nhận
AI_URL = "http://localhost:11434/api/generate"
AI_MODE = "analyst"                # "analyst" = AI phân tích → buy/sell/hold
                                   # "confirm" = AI chỉ xác nhận tín hiệu (chế độ cũ)
AI_ANALYST_MODEL = "deepseek-r1:8b"   # model phân tích thị trường
AI_CONFIDENCE_THRESHOLD = 70       # chỉ vào lệnh khi AI >= 70% tự tin

# ── Xuất trạng thái cho dashboard Lunox ────────────────────
STATUS_JSON = "bot_status.json"    # dashboard đọc file này
