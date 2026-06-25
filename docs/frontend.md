# Lunox Trading Dashboard — Frontend Reference

## Tổng quan

Static frontend dashboard cho nền tảng trading tự động **Lunox**.  
Không có backend — toàn bộ dữ liệu hiện đang hardcode (demo mode).

**Stack:** Vanilla HTML5 · CSS3 · Canvas 2D API · Zero dependencies

---

## Cấu trúc file

```
/
├── index.html                  # Markup duy nhất
├── styles.css                  # Toàn bộ stylesheet
├── script.js                   # Chart canvas + interactions
├── assets/
│   ├── pnl-robot-Photoroom.png # Mascot robot (PNG, nền trong suốt)
│   ├── center-console-v3-cutout.png  # Ảnh console giữa (PNG, nền trong suốt)
│   ├── metric-frame-photoroom.png    # Frame khung card metric
│   └── center-console-v2-*.png       # Phiên bản cũ (không dùng)
└── docs/
    └── frontend.md             # Tài liệu này
```

---

## Design tokens (CSS variables)

Khai báo trong `:root` của `styles.css`:

| Biến | Giá trị | Dùng cho |
|------|---------|----------|
| `--gold` | `#d99d45` | Accent màu vàng trung bình |
| `--gold-bright` | `#ffd37a` | Glow, border highlight |
| `--green` | `#21d984` | PnL dương, win rate, trạng thái tốt |
| `--red` | `#ff6575` | PnL âm, cảnh báo |
| `--text` | `#f1f3f8` | Text chính |
| `--muted` | `#8a91a3` | Label phụ, timestamp |
| `--side-w` | `210px` | Chiều rộng sidebar |

---

## Typography

| Role | Font | Weight |
|------|------|--------|
| Body / UI labels | Inter | 400–800 |
| Số liệu tài chính | Orbitron | 600–800 |

---

## Layout

Dashboard dùng **CSS Grid 2 cột**: `sidebar (210px) | main (1fr)`.

```
┌─────────────┬─────────────────────────────────────────┐
│   sidebar   │  topbar                                  │
│   .logo     │  demo-bar                                │
│   .menu     │  stats-row  [4 metric cards]             │
│   .rate-ring│  workbench                               │
│   .logout   │    ├── portfolio-block  (absolute left)  │
│             │    ├── bot-block        (absolute center) │
│             │    ├── calendar-block   (absolute right)  │
│             │    ├── settings-list    (absolute bottom) │
│             │    └── liquid-block     (absolute bottom) │
└─────────────┴─────────────────────────────────────────┘
```

> `.workbench` là `position: relative; overflow: hidden` — các panel bên trong dùng `position: absolute` để đặt tự do.

---

## Components

### Sidebar

- **Logo** — CSS-drawn chữ "L" với skewY transform + glow filter
- **Nav menu** — `<a class="menu-item">` với icon CSS (`::before`/`::after`)
- **Rate ring** — SVG circle với `stroke-dashoffset` tính từ `--rate` CSS variable
- **Logout button** — `<button class="logout-btn">`

**Để đổi win rate:**
```html
<div class="rate-ring" style="--rate: 75.5">
```

### Metric Cards (`.metric-card`)

4 card ở `stats-row`, dùng ảnh frame PNG làm background.  
Màu số liệu: thêm class `.positive` hoặc `.negative`.

```html
<article class="metric-card">
  <span>Tên chỉ số</span>
  <strong class="positive">+1234.56</strong>
  <small>Ghi chú phụ</small>
  <i class="card-symbol bars"></i>   <!-- hoặc coin / trophy -->
</article>
```

### PnL Robot (`.pnl-robot`)

Ảnh mascot đặt `position: absolute` trên `stats-row` (z-index 80).  
File: `assets/pnl-robot-cutout.png` — **PNG nền trong suốt, kích thước gốc ~400×500px**.

### Portfolio Chart (`#portfolioChart`)

Canvas 2D với hiệu ứng 3D perspective qua CSS transform:
```css
transform: perspective(760px) rotateX(55deg) rotateZ(-32deg);
```
Vẽ trong `drawPortfolio()` — dữ liệu tĩnh trong mảng `values[]`.

### Bot Block

Gồm 3 phần xếp chồng:
1. `.bot-config` — card cấu hình (z-index 5)
2. `.console-machine::before` — ảnh console PNG đè lên (z-index 2)
3. `.bot-numbers` — 3 số PnL/ROI/Drawdown (z-index 3)

> Nút "Đang chạy" bị ẩn (`opacity: 0`) vì nằm dưới ảnh console. Toggle vẫn hoạt động qua JS nếu muốn bật lại.

### SVG Connector Lines

`<svg class="card-connectors">` vẽ 4 đường cong Bezier từ 4 card metric xuống điểm trung tâm console.  
Animation: `connectorDraw` (vẽ đường) → `connectorPulse` (nhấp nháy lặp lại).

### Economic Calendar (`.calendar-block`)

```html
<article class="event low | medium | high">
  <time>HH:MM</time>
  <div><b>Tên sự kiện</b><small>Chi tiết</small></div>
  <strong>MỨC ĐỘ</strong>
</article>
```

Màu badge mức độ được map qua CSS class:
- `.low` → green
- `.medium` → gold
- `.high` → red *(chưa được định nghĩa, cần thêm)*

### Settings Toggles

Checkbox ẩn + `<span>` CSS toggle. State được lưu trong DOM, không persist.

### Liquid Chart (`#liquidChart`)

Canvas nhỏ ở góc dưới phải. Vẽ đường line chart đơn giản (không Bezier) trong `drawLiquid()`.

---

## JavaScript (script.js)

Toàn bộ code bọc trong IIFE để tránh leak global scope.

### Hàm chính

| Hàm | Mục đích |
|-----|----------|
| `setup(canvas)` | Cấu hình canvas theo DPR, trả về `{ctx, w, h}` |
| `roundedRect(ctx, x, y, w, h, r)` | Vẽ rectangle bo góc vào path hiện tại |
| `buildCurvePath(ctx, pts, xFn, yFn)` | Vẽ Bezier spline qua mảng điểm |
| `drawPortfolio()` | Vẽ toàn bộ portfolio chart |
| `drawLiquid()` | Vẽ liquid chart |
| `drawAll()` | Gọi cả hai, dùng cho init + resize |

### Thay dữ liệu chart

```js
// Trong drawPortfolio():
const values = [22, 30, 28, 42, ...];  // thay bằng giá trị thực

// Trong drawLiquid():
const data = [34, 43, 39, 55, ...];    // thay bằng giá trị thực
```

---

## Responsive breakpoints

| Breakpoint | Thay đổi |
|-----------|---------|
| `> 1100px` | Layout đầy đủ, sidebar hiển thị, panel absolute |
| `≤ 1100px` | Sidebar ẩn, shell full-screen, workbench dạng grid flow |
| `≤ 640px` | Stats-row 1 cột, ẩn quick-stats và top icons |

---

## Assets yêu cầu

| File | Kích thước đề xuất | Ghi chú |
|------|--------------------|---------|
| `pnl-robot-Photoroom.png` | ~400×500px | PNG transparent, mascot robot vàng-đen |
| `center-console-v3-cutout.png` | ~700×450px | PNG transparent, console 3D |
| `metric-frame-photoroom.png` | ~400×200px | PNG frame viền vàng cho card |

---

## Mở rộng / TODO

- [ ] Kết nối API thực để thay thế dữ liệu hardcode trong `values[]` / `data[]`
- [ ] Persist trạng thái toggle settings (localStorage)
- [ ] Thêm class `.high` cho calendar event mức độ cao
- [ ] Thêm routing thực cho các menu item (SPA hoặc multi-page)
- [ ] Thêm animation khi load số liệu (count-up effect cho metric cards)
- [ ] Bổ sung `aria-label` cho các icon-only button
