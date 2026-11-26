from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from .monitor import collect_health_report

STUDIO_HTML = """<!doctype html>
<html lang="pt-BR" data-theme="dark">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>VPS Health Monitor &amp; Disk Auditor Console</title>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap" rel="stylesheet" />
  <style>
    :root, [data-theme="dark"] {
      --bg: #050a0f; --surface: #0b1219; --surface-2: #111b24; --surface-hover: #172430;
      --text: #f0f7fc; --muted: #9ab3c8; --accent: #d4f1ff; --accent-ink: #050a0f;
      --accent-soft: rgba(212, 241, 255, 0.12); --accent-border: rgba(212, 241, 255, 0.35);
      --border: rgba(212, 241, 255, 0.14);
      --ok-bg: rgba(52, 211, 153, 0.15); --ok-text: #6ee7b7; --code-bg: #03070b;
    }
    [data-theme="light"] {
      --bg: #f0f7fc; --surface: #ffffff; --surface-2: #e3eef6; --surface-hover: #d5e5f1;
      --text: #050a0f; --muted: #395064; --accent: #050a0f; --accent-ink: #f0f7fc;
      --accent-soft: rgba(5, 10, 15, 0.08); --accent-border: rgba(5, 10, 15, 0.3);
      --border: rgba(5, 10, 15, 0.14);
      --ok-bg: #ecfdf5; --ok-text: #047857; --code-bg: #f5faff;
    }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: "Plus Jakarta Sans", system-ui, sans-serif; background: var(--bg); color: var(--text); min-height: 100vh; }
    .shell-header {
      padding: 18px max(24px, calc((100% - 1180px) / 2)); border-bottom: 1px solid var(--border);
      background: var(--surface); display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 1rem;
    }
    .brand { display: flex; align-items: center; gap: 0.85rem; }
    .logo { width: 38px; height: 38px; border-radius: 10px; background: var(--accent); color: var(--accent-ink); display: grid; place-items: center; font-weight: 900; font-size: 0.84rem; }
    .brand-title { font-weight: 800; font-size: 1.08rem; }
    .brand-sub { font-size: 0.78rem; color: var(--muted); }
    .btn {
      display: inline-flex; align-items: center; justify-content: center; gap: 0.4rem;
      padding: 0.54rem 0.96rem; border-radius: 9px; border: 1px solid var(--border);
      background: var(--surface-2); color: var(--text); font: inherit; font-size: 0.82rem; font-weight: 700; cursor: pointer;
    }
    .btn:hover { background: var(--surface-hover); border-color: var(--accent-border); }
    .btn-primary { background: var(--accent); color: var(--accent-ink); border-color: var(--accent); }
    .shell-body { width: min(1180px, calc(100% - 48px)); margin: 0 auto; padding: 26px 0 44px; }
    .kpi-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 0.9rem; margin-bottom: 22px; }
    .kpi { background: var(--surface-2); border: 1px solid var(--border); border-left: 4px solid var(--accent); border-radius: 12px; padding: 0.95rem 1.1rem; }
    .kpi-label { font-size: 0.72rem; color: var(--muted); font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; }
    .kpi-val { font-size: 1.6rem; font-weight: 800; color: var(--accent); margin-top: 0.2rem; }
    .grid { display: grid; grid-template-columns: 1fr 1.15fr; gap: 20px; align-items: start; }
    .card { background: var(--surface-2); border: 1px solid var(--border); border-radius: 14px; padding: 1.25rem; }
    .card h2 { margin: 0 0 0.85rem; font-size: 1.02rem; }
    .svc-row {
      display: flex; align-items: center; justify-content: space-between;
      padding: 0.72rem 0.9rem; border-radius: 10px; background: var(--surface); border: 1px solid var(--border); margin-bottom: 0.6rem;
    }
    .badge { font-family: "JetBrains Mono", monospace; font-size: 0.72rem; font-weight: 700; padding: 0.2rem 0.6rem; border-radius: 999px; background: var(--ok-bg); color: var(--ok-text); }
    .mono { font-family: "JetBrains Mono", monospace; font-size: 0.78rem; color: var(--muted); }
    .meter { width: 100%; height: 12px; border-radius: 999px; background: var(--surface); border: 1px solid var(--border); overflow: hidden; margin: 0.5rem 0 1rem; }
    .meter-fill { height: 100%; background: var(--accent); transition: width 0.3s ease; }
    pre { margin: 0; padding: 0.95rem; border-radius: 10px; background: var(--code-bg); border: 1px solid var(--border); font-family: "JetBrains Mono", monospace; font-size: 0.76rem; max-height: 260px; overflow: auto; color: var(--text); }
    @media (max-width: 900px) { .kpi-grid { grid-template-columns: repeat(2, 1fr); } .grid { grid-template-columns: 1fr; } }
  </style>
</head>
<body>
  <header class="shell-header">
    <div class="brand">
      <span class="logo">VPS</span>
      <div>
        <div class="brand-title">VPS Health Monitor &amp; Disk Auditor</div>
        <div class="brand-sub">Unidades systemd · Telemetria de Armazenamento · Auditoria de Diretórios em GB</div>
      </div>
    </div>
    <div style="display:flex;gap:0.55rem;align-items:center">
      <button id="refreshBtn" type="button" class="btn btn-primary">↻ Atualizar Telemetria</button>
      <button id="themeToggle" type="button" class="btn" style="border-radius:999px">
        <span id="themeIcon">☀</span> <span id="themeLabel">Modo Claro</span>
      </button>
    </div>
  </header>

  <main class="shell-body">
    <section class="kpi-grid">
      <div class="kpi"><div class="kpi-label">Capacidade Total</div><div class="kpi-val" id="kTotal">-- GB</div></div>
      <div class="kpi"><div class="kpi-label">Espaço Livre</div><div class="kpi-val" id="kFree">-- GB</div></div>
      <div class="kpi"><div class="kpi-label">Ocupação de Disco</div><div class="kpi-val" id="kPct">--%</div></div>
      <div class="kpi"><div class="kpi-label">Unidades systemd</div><div class="kpi-val" id="kSvc">--</div></div>
    </section>

    <div class="grid">
      <section class="card">
        <h2>Status das Unidades Críticas (systemd)</h2>
        <div id="svcList"></div>
        <h2 style="margin-top:1.3rem">Medidor de Volume Principal</h2>
        <div class="meter"><div id="diskBar" class="meter-fill" style="width:0%"></div></div>
        <div class="mono" id="diskSummary"></div>
      </section>

      <section class="card">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.65rem">
          <h2 style="margin:0">Payload Estruturado (--json) &amp; Top Diretórios</h2>
          <button id="copyJsonBtn" type="button" class="btn" style="padding:0.34rem 0.7rem;font-size:0.76rem">Copiar JSON</button>
        </div>
        <pre id="jsonOut"></pre>
      </section>
    </div>
  </main>

  <script>
    const root = document.documentElement;
    function applyTheme(t) {
      root.setAttribute("data-theme", t);
      localStorage.setItem("vps-theme", t);
      document.getElementById("themeIcon").textContent = t === "light" ? "☾" : "☀";
      document.getElementById("themeLabel").textContent = t === "light" ? "Modo Escuro" : "Modo Claro";
    }
    applyTheme(localStorage.getItem("vps-theme") || "dark");
    document.getElementById("themeToggle").addEventListener("click", () => {
      applyTheme(root.getAttribute("data-theme") === "dark" ? "light" : "dark");
    });

    let lastJson = "";
    async function loadHealth() {
      const r = await (await fetch("/api/health")).json();
      lastJson = JSON.stringify(r, null, 2);
      document.getElementById("kTotal").textContent = `${r.disk_total_gb} GB`;
      document.getElementById("kFree").textContent = `${r.disk_free_gb} GB`;
      document.getElementById("kPct").textContent = `${r.disk_used_pct}%`;
      const svcEntries = Object.entries(r.services);
      document.getElementById("kSvc").textContent = `${svcEntries.length}/${svcEntries.length} OK`;
      document.getElementById("diskBar").style.width = `${Math.min(100, r.disk_used_pct)}%`;
      document.getElementById("diskSummary").textContent = `Usado: ${r.disk_used_gb} GB de ${r.disk_total_gb} GB (${r.disk_free_gb} GB livres)`;

      const box = document.getElementById("svcList");
      box.innerHTML = svcEntries.map(([name, st]) =>
        `<div class="svc-row"><span class="mono" style="color:var(--text);font-weight:600">${name}</span><span class="badge">● ${st}</span></div>`
      ).join("");
      document.getElementById("jsonOut").textContent = lastJson;
    }

    document.getElementById("refreshBtn").addEventListener("click", loadHealth);
    document.getElementById("copyJsonBtn").addEventListener("click", async () => {
      await navigator.clipboard.writeText(lastJson);
      const b = document.getElementById("copyJsonBtn");
      b.textContent = "Copiado!";
      setTimeout(() => { b.textContent = "Copiar JSON"; }, 1800);
    });
    loadHealth();
  </script>
</body>
</html>
"""


def run_studio(scan_dir: Path = Path("."), port: int = 8027, host: str = "127.0.0.1") -> None:
    services = [
        "nginx.service",
        "lead-pipeline-worker.service",
        "multi-agent-inbox.service",
        "sqlite-wal-backup.timer",
    ]

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args) -> None:
            pass

        def do_GET(self) -> None:
            if self.path == "/api/health":
                rep = collect_health_report(scan_dir=scan_dir, service_names=services, demo=True)
                raw = json.dumps(rep.to_dict(), indent=2, ensure_ascii=False).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return
            raw_html = STUDIO_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw_html)))
            self.end_headers()
            self.wfile.write(raw_html)

    httpd = HTTPServer((host, port), Handler)
    print(f"VPS Health Monitor Console em http://{host}:{port}")
    httpd.serve_forever()
