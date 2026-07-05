(function () {
  const portfolio = document.getElementById("portfolioChart");
  const liquid    = document.getElementById("liquidChart");

  /* Sets up a canvas for the current DPR and returns {ctx, w, h} */
  function setup(canvas) {
    const dpr  = window.devicePixelRatio || 1;
    const rect = canvas.getBoundingClientRect();
    canvas.width  = Math.max(1, Math.floor(rect.width  * dpr));
    canvas.height = Math.max(1, Math.floor(rect.height * dpr));
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx, w: rect.width, h: rect.height };
  }

  function roundedRect(ctx, x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y,     x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x,     y + h, r);
    ctx.arcTo(x,     y + h, x,     y,     r);
    ctx.arcTo(x,     y,     x + w, y,     r);
    ctx.closePath();
  }

  /* Draws a smooth bezier curve through (xFn(i), yFn(v)) points */
  function buildCurvePath(ctx, pts, xFn, yFn) {
    pts.forEach((v, i) => {
      const px = xFn(i), py = yFn(v);
      if (i === 0) { ctx.moveTo(px, py); return; }
      const cx = (xFn(i - 1) + px) / 2;
      ctx.bezierCurveTo(cx, yFn(pts[i - 1]), cx, py, px, py);
    });
  }

  function drawPortfolio() {
    if (!portfolio) return;
    const { ctx, w, h } = setup(portfolio);
    ctx.clearRect(0, 0, w, h);

    /* Background */
    roundedRect(ctx, 0, 0, w, h, 16);
    const bg = ctx.createLinearGradient(0, 0, w, h);
    bg.addColorStop(0, "#242b38");
    bg.addColorStop(1, "#070a0f");
    ctx.fillStyle = bg;
    ctx.fill();

    /* Grid lines */
    for (let i = 0; i < 10; i++) {
      ctx.strokeStyle = `rgba(255, 211, 122, ${0.08 - i * 0.004})`;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(22 + i * 23, h - 24);
      ctx.lineTo(w - 16, h - 132 + i * 5);
      ctx.stroke();
    }

    const values = [22, 30, 28, 42, 39, 52, 50, 61, 59, 73, 68, 84, 78, 96];
    const min = Math.min(...values), max = Math.max(...values);
    const padX = 20, padTop = 20, padBottom = 20;
    const xFn  = (i) => padX + (i / (values.length - 1)) * (w - padX * 2);
    const yFn  = (v) => padTop + (1 - (v - min) / (max - min)) * (h - padTop - padBottom);

    /* Fill area under the curve */
    ctx.beginPath();
    buildCurvePath(ctx, values, xFn, yFn);
    ctx.lineTo(w - padX, h - padBottom);
    ctx.lineTo(padX,     h - padBottom);
    ctx.closePath();
    const fill = ctx.createLinearGradient(0, padTop, 0, h);
    fill.addColorStop(0,   "rgba(255, 211, 122, .88)");
    fill.addColorStop(.46, "rgba(33,  217, 132, .72)");
    fill.addColorStop(1,   "rgba(33,  217, 132, .08)");
    ctx.fillStyle = fill;
    ctx.fill();

    /* Stroke line on top */
    ctx.beginPath();
    buildCurvePath(ctx, values, xFn, yFn);
    ctx.strokeStyle  = "#ffd37a";
    ctx.lineWidth    = 4;
    ctx.shadowColor  = "rgba(255, 211, 122, .85)";
    ctx.shadowBlur   = 14;
    ctx.stroke();
    ctx.shadowBlur   = 0;
  }

  function drawLiquid() {
    if (!liquid) return;
    const { ctx, w, h } = setup(liquid);
    ctx.clearRect(0, 0, w, h);
    roundedRect(ctx, 0, 0, w, h, 9);
    ctx.fillStyle = "rgba(4, 8, 13, .58)";
    ctx.fill();

    const data = [34, 43, 39, 55, 49, 66, 58, 75, 70, 88, 79, 96];
    const min  = Math.min(...data), max = Math.max(...data);
    const xFn  = (i) => 8 + (i / (data.length - 1)) * (w - 16);
    const yFn  = (v) => 8 + (1 - (v - min) / (max - min)) * (h - 18);
    const line = (v, i) => i ? ctx.lineTo(xFn(i), yFn(v)) : ctx.moveTo(xFn(i), yFn(v));

    /* Fill area */
    ctx.beginPath();
    data.forEach(line);
    ctx.lineTo(w - 8, h - 6);
    ctx.lineTo(8,     h - 6);
    ctx.closePath();
    const fill = ctx.createLinearGradient(0, 0, 0, h);
    fill.addColorStop(0, "rgba(31, 166, 255, .55)");
    fill.addColorStop(1, "rgba(31, 166, 255, 0)");
    ctx.fillStyle = fill;
    ctx.fill();

    /* Stroke line */
    ctx.beginPath();
    data.forEach(line);
    ctx.strokeStyle = "#2fb7ff";
    ctx.lineWidth   = 2;
    ctx.shadowColor = "rgba(47, 183, 255, .85)";
    ctx.shadowBlur  = 8;
    ctx.stroke();
    ctx.shadowBlur  = 0;
  }

  function drawAll() { drawPortfolio(); drawLiquid(); }

  drawAll();
  window.addEventListener("resize", drawAll);

  /* Active nav highlight */
  document.querySelectorAll(".menu-item").forEach((item) => {
    item.addEventListener("click", (e) => {
      e.preventDefault();
      document.querySelector(".menu-item.active")?.classList.remove("active");
      item.classList.add("active");
    });
  });

  /* Bot start / stop toggle */
  const botToggle = document.getElementById("botToggle");
  if (botToggle) {
    botToggle.addEventListener("click", async () => {
      const isRunning = botToggle.classList.contains("running");
      const newStatus = isRunning ? "stopped" : "running";
      botToggle.classList.toggle("running");
      botToggle.textContent = isRunning ? "▶ Bắt đầu" : "▮▮ Dừng";
      botToggle.style.background = isRunning
        ? "linear-gradient(#f0b868, #c57e32)"
        : "linear-gradient(#43efa0, #18b96c)";
      try {
        await fetch("bot/bot_command.json", {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ status: newStatus }),
        });
      } catch (e) {
        console.warn("Cannot write bot command (read-only server)", e);
      }
    });
  }

  /* ── Live bot status — đọc bot/bot_status.json do bot Python ghi ── */
  const BOT_STATUS_URL = "bot/bot_status.json";
  const BOT_POLL_MS = 5000;
  const $id = (id) => document.getElementById(id);

  const fmtMoney = (n) =>
    n == null ? "--" : Number(n).toLocaleString("en-US", { maximumFractionDigits: 2 });

  function setStat(slot, label, value, cls) {
    const l = $id(`botStat${slot}Label`), v = $id(`botStat${slot}`);
    if (!l || !v) return;
    l.textContent = label;
    v.textContent = value;
    v.className = cls;
  }

  function renderBotStatus(s) {
    const live = $id("botLive");
    if (live) {
      live.classList.remove("offline");
      live.classList.toggle("halted", !!s.halted);
      live.querySelector("em").textContent = s.halted
        ? "Đã dừng (kill-switch)"
        : "Bot online";
    }

    const toggle = $id("botToggle");
    if (toggle) {
      const isRunning = s.running !== false && !s.halted;
      toggle.classList.toggle("running", isRunning);
      toggle.textContent = isRunning ? "▮▮ Dừng" : "▶ Bắt đầu";
      toggle.style.background = isRunning
        ? "linear-gradient(#43efa0, #18b96c)"
        : "linear-gradient(#f0b868, #c57e32)";
    }

    const badge = $id("modeBadge");
    if (badge) {
      badge.textContent = s.mode || "DEMO";
      badge.classList.toggle("live", s.mode === "LIVE");
    }
    const modeText = $id("modeText");
    const updatedAt = (s.updated || "").replace("T", " ");
    const aiMode = s.ai_mode ? ` · Mode: ${s.ai_mode}` : "";
    if (modeText) modeText.textContent = `Bot ${s.mode === "LIVE" ? "LIVE" : "demo"}${aiMode} · cập nhật ${updatedAt}`;

    const positions = s.open_positions || [];
    const count = $id("botOpenCount");
    if (count) count.textContent = `${positions.length} lệnh đang mở`;
    const updated = $id("botUpdated");
    if (updated) updated.textContent = `◷ ${updatedAt.split(" ")[1] || updatedAt}`;

    const pl = Number(s.daily_pl_percent) || 0;
    setStat(1, "Balance", fmtMoney(s.balance), "");
    setStat(2, "Equity", fmtMoney(s.equity), "");
    setStat(3, "PnL Ngày", `${pl >= 0 ? "+" : ""}${pl.toFixed(2)}%`, pl >= 0 ? "positive" : "negative");

    const list = $id("botEvents");
    if (list) {
      const items = (s.events || []).slice(-3).reverse();
      list.hidden = items.length === 0;
      list.innerHTML = items.map((e) => `<li>${String(e)
        .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")}</li>`).join("");
    }
  }

  function renderBotOffline() {
    const live = $id("botLive");
    if (live) {
      live.classList.add("offline");
      live.classList.remove("halted");
      live.querySelector("em").textContent = "Bot offline — dữ liệu demo";
    }
  }

  async function pollBotStatus() {
    try {
      const r = await fetch(BOT_STATUS_URL, { cache: "no-store" });
      if (!r.ok) throw new Error(r.status);
      const s = await r.json();

      // Kiểm tra bot_command.json để xem nút stop/start
      try {
        const cmdRes = await fetch("bot/bot_command.json", { cache: "no-store" });
        if (cmdRes.ok) {
          const cmd = await cmdRes.json();
          s.running = cmd.status !== "stopped";
        }
      } catch (e) {
        // Nếu không đọc được file, cứ dùng s.running từ bot_status.json
      }

      renderBotStatus(s);
    } catch {
      renderBotOffline();
    }
  }

  pollBotStatus();
  setInterval(pollBotStatus, BOT_POLL_MS);
})();
