/* ==========================================================================
   WIRED RECON // ワイヤード・リコン — Interactive Landing Page Script
   - Authentic 0/1 binary rain canvas using core/logger.py hex colors
   - Interactive Rich CLI terminal simulator
   - Live wired-recon command builder & copy-to-clipboard handlers
   ========================================================================== */

(() => {
  "use strict";

  /* ------------------------------------------------------------------------
     1. Authentic 0/1 Binary Rain Canvas (matching core/logger.py rain_colors)
     ------------------------------------------------------------------------ */
  const canvas = document.getElementById("wired-rain");
  const rainToggle = document.getElementById("rain-toggle");
  const rainStateEl = document.getElementById("rain-state");
  const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const RAIN_COLORS = ["#527d9d", "#739fbe", "#9fcbe4", "#d9f1ff"];
  let rainRunning = !prefersReduced;
  let rafId = null;

  if (canvas && canvas.getContext) {
    const ctx = canvas.getContext("2d");
    const fontSize = 15;
    let columns = 0;
    let drops = [];
    let frame = 0;
    let lastTick = 0;

    const resize = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
      columns = Math.max(1, Math.floor(canvas.width / (fontSize * 1.6)));
      drops = Array.from({ length: columns }, (_, i) => (i * 7) % Math.max(10, Math.floor(canvas.height / fontSize)));
    };

    const drawRain = (now) => {
      if (!rainRunning) return;
      rafId = requestAnimationFrame(drawRain);

      // Throttle to ~14 FPS to mirror core/logger.py refresh_per_second=14
      if (now - lastTick < 72) return;
      lastTick = now;
      frame += 1;

      ctx.fillStyle = "rgba(5, 8, 13, 0.22)";
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      ctx.font = `500 ${fontSize}px "JetBrains Mono", monospace`;

      for (let i = 0; i < columns; i++) {
        const x = i * fontSize * 1.6;
        const y = drops[i] * fontSize;
        const bit = (frame + i + drops[i]) % 2 === 0 ? "0" : "1";
        const color = RAIN_COLORS[(frame + i) % RAIN_COLORS.length];

        ctx.fillStyle = color;
        ctx.fillText(bit, x, y);

        if (y > canvas.height && Math.random() > 0.96) {
          drops[i] = 0;
        } else {
          drops[i] += 1;
        }
      }
    };

    const setRainEnabled = (enabled) => {
      rainRunning = enabled;
      canvas.classList.toggle("is-hidden", !enabled);
      if (rainToggle) rainToggle.setAttribute("aria-pressed", String(enabled));
      if (rainStateEl) rainStateEl.textContent = enabled ? "ON" : "OFF";

      if (enabled) {
        if (rafId) cancelAnimationFrame(rafId);
        rafId = requestAnimationFrame(drawRain);
      } else if (rafId) {
        cancelAnimationFrame(rafId);
        rafId = null;
      }
    };

    resize();
    window.addEventListener("resize", resize);
    setRainEnabled(rainRunning);

    if (rainToggle) {
      rainToggle.addEventListener("click", () => setRainEnabled(!rainRunning));
    }
  }

  /* ------------------------------------------------------------------------
     2. Interactive Rich CLI Terminal Simulator
     ------------------------------------------------------------------------ */
  const terminalOutput = document.getElementById("terminal-output");
  const termTabs = document.querySelectorAll(".term-tab");
  const replayBtn = document.getElementById("replay-terminal");

  const BANNER_HTML = `
    <div class="term-banner">
      <span class="term-banner-title">WIRED RECON</span>
      <span class="term-banner-jp">ワイヤード・リコン</span>
      <span class="term-banner-tag">PRESENT SCAN <span class="t-dim">//</span> PRESENT RECON</span>
      <span class="term-banner-sub">NETWORK SURFACE MAPPING</span>
    </div>
  `;

  const SCENARIOS = {
    all: {
      cmd: "wired-recon -t lab.example.internal --all --concurrency 100 -o report.html",
      lines: [
        { html: BANNER_HTML },
        { html: `<span class="t-sec">━━━ PORT SCAN (L4 TCP) ━━━</span>` },
        { html: `<span class="t-info">[*]</span> Scanning top20 TCP ports on lab.example.internal (10.10.14.22)...` },
        { html: `<span class="t-ok">[+]</span> 22/tcp   open  ssh     OpenSSH 9.6p1` },
        { html: `<span class="t-ok">[+]</span> 80/tcp   open  http    nginx/1.26.2` },
        { html: `<span class="t-ok">[+]</span> 443/tcp  open  https   TLSv1.3 (lab.example.internal)` },
        { html: `<span class="t-info">[*]</span> Auto-inferred HTTP target from open ports: <span class="t-cyan">https://lab.example.internal:443</span>` },
        { html: `<span class="t-sec">━━━ SUBDOMAIN DISCOVERY (DNS + CRT.SH) ━━━</span>` },
        { html: `<span class="t-ok">[+]</span> api.lab.example.internal     → 10.10.14.22 (DNS)` },
        { html: `<span class="t-ok">[+]</span> staging.lab.example.internal → 10.10.14.25 (crt.sh)` },
        { html: `<span class="t-sec">━━━ DIRECTORY &amp; VHOST FUZZING ━━━</span>` },
        { html: `<span class="t-ok">[+]</span> /api/v1/health   [200 OK]  184 B` },
        { html: `<span class="t-ok">[+]</span> /metrics         [403]     548 B` },
        { html: `<span class="t-ok">[+]</span> Host: admin.lab.example.internal  [200 OK]  4,120 B (baseline diff)` },
        { html: `<span class="t-info">[*]</span> Offline HTML report written to <span class="t-cyan">report.html</span> (0 extra requests)` },
      ],
    },
    ports: {
      cmd: "wired-recon -t 10.10.14.22 --ports 22,80,443,8000-8090 --no-banner",
      lines: [
        { html: `<span class="t-sec">━━━ PORT SCAN (L4 TCP) ━━━</span>` },
        { html: `<span class="t-info">[*]</span> Target resolved: 10.10.14.22 (IPv4) | 94 ports | concurrency=50` },
        { html: `<span class="t-cyan">PORT     STATE  SERVICE  BANNER</span>` },
        { html: `<span class="t-dim">──────────────────────────────────────────────────────</span>` },
        { html: `<span class="t-ok">22/tcp   open   ssh      SSH-2.0-OpenSSH_9.6p1 Ubuntu</span>` },
        { html: `<span class="t-ok">80/tcp   open   http     HTTP/1.1 301 Moved Permanently (nginx)</span>` },
        { html: `<span class="t-ok">443/tcp  open   https    TLSv1.3 | CN=lab.example.internal</span>` },
        { html: `<span class="t-ok">8080/tcp open   http-alt Werkzeug/3.0.3 Python/3.12</span>` },
        { html: `<span class="t-info">[*]</span> Completed in 0.42s — 4 open ports discovered.` },
      ],
    },
    subdomains: {
      cmd: "wired-recon -t lab.example.internal --subdomains --no-banner",
      lines: [
        { html: `<span class="t-sec">━━━ SUBDOMAIN DISCOVERY ━━━</span>` },
        { html: `<span class="t-info">[*]</span> Checking wildcard DNS behavior for *.lab.example.internal...` },
        { html: `<span class="t-ok">[+]</span> No wildcard catch-all detected. Running async DNS + crt.sh...` },
        { html: `<span class="t-cyan">SUBDOMAIN                      IP ADDRESS    SOURCE</span>` },
        { html: `<span class="t-dim">──────────────────────────────────────────────────────</span>` },
        { html: `<span class="t-ok">api.lab.example.internal       10.10.14.22   dns-wordlist</span>` },
        { html: `<span class="t-ok">auth.lab.example.internal      10.10.14.23   crt.sh</span>` },
        { html: `<span class="t-ok">staging.lab.example.internal   10.10.14.25   dns+crt.sh</span>` },
        { html: `<span class="t-info">[*]</span> 3 unique subdomains verified.` },
      ],
    },
    dirs: {
      cmd: "wired-recon -t https://lab.example.internal --dirs --delay 0.05 --no-banner",
      lines: [
        { html: `<span class="t-sec">━━━ DIRECTORY FUZZING (L7 HTTP) ━━━</span>` },
        { html: `<span class="t-info">[*]</span> Calibrating Soft-404 baseline signature...` },
        { html: `<span class="t-warn">[!]</span> Baseline 404 fingerprint: status=404, size=153B` },
        { html: `<span class="t-cyan">PATH                 STATUS   SIZE     REDIRECT</span>` },
        { html: `<span class="t-dim">──────────────────────────────────────────────────────</span>` },
        { html: `<span class="t-ok">/robots.txt          200      118 B    —</span>` },
        { html: `<span class="t-ok">/api/v1/health       200      184 B    —</span>` },
        { html: `<span class="t-ok">/admin               302      0 B      /admin/login</span>` },
        { html: `<span class="t-ok">/backup.zip          403      548 B    —</span>` },
        { html: `<span class="t-info">[*]</span> 4 interesting paths surfaced (Soft-404 noise filtered).` },
      ],
    },
    vhosts: {
      cmd: "wired-recon -t https://10.10.14.22 --vhosts --insecure --no-banner",
      lines: [
        { html: `<span class="t-sec">━━━ VIRTUAL HOST PROBING ━━━</span>` },
        { html: `<span class="t-info">[*]</span> Capturing default Host baseline (status=404, len=153B)...` },
        { html: `<span class="t-cyan">HOST HEADER                    STATUS   SIZE     DELTA</span>` },
        { html: `<span class="t-dim">──────────────────────────────────────────────────────</span>` },
        { html: `<span class="t-ok">admin.lab.example.internal     200      4,120 B  +3,967 B</span>` },
        { html: `<span class="t-ok">grafana.lab.example.internal   302      29 B     /login</span>` },
        { html: `<span class="t-ok">dev-api.lab.example.internal   401      88 B     WWW-Auth</span>` },
        { html: `<span class="t-info">[*]</span> 3 virtual hosts diverged from baseline.` },
      ],
    },
  };

  let activeMode = "all";
  let streamTimers = [];

  const clearTimers = () => {
    streamTimers.forEach((id) => clearTimeout(id));
    streamTimers = [];
  };

  const renderTerminalMode = (mode) => {
    if (!terminalOutput || !SCENARIOS[mode]) return;
    activeMode = mode;
    clearTimers();
    terminalOutput.innerHTML = "";

    const scenario = SCENARIOS[mode];
    const promptLine = document.createElement("div");
    promptLine.className = "term-line";
    promptLine.innerHTML = `<span class="term-prompt">nur@wired:~$</span> <span class="term-cmd">${scenario.cmd}</span>`;
    terminalOutput.appendChild(promptLine);

    scenario.lines.forEach((item, index) => {
      const delay = prefersReduced ? 0 : 90 + index * 95;
      const timerId = setTimeout(() => {
        const line = document.createElement("div");
        line.className = "term-line";
        line.innerHTML = item.html;
        terminalOutput.appendChild(line);
        terminalOutput.scrollTop = terminalOutput.scrollHeight;
      }, delay);
      streamTimers.push(timerId);
    });
  };

  termTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      termTabs.forEach((t) => {
        t.classList.remove("is-active");
        t.setAttribute("aria-selected", "false");
      });
      tab.classList.add("is-active");
      tab.setAttribute("aria-selected", "true");
      renderTerminalMode(tab.dataset.mode);
    });
  });

  if (replayBtn) {
    replayBtn.addEventListener("click", () => renderTerminalMode(activeMode));
  }

  renderTerminalMode("all");

  /* ------------------------------------------------------------------------
     3. Interactive CLI Command Builder
     ------------------------------------------------------------------------ */
  const targetInput = document.getElementById("target-input");
  const targetHint = document.getElementById("target-hint");
  const moduleChips = document.querySelectorAll("#module-chips .chip");
  const extraChips = document.querySelectorAll("#extra-chips .chip");
  const concurrencyRange = document.getElementById("concurrency-range");
  const concurrencyVal = document.getElementById("concurrency-val");
  const formatSelect = document.getElementById("format-select");
  const generatedCmd = document.getElementById("generated-cmd");

  // Strict allowlist matching cli/recon.py target syntax (blocks shell metacharacters)
  const UNSAFE_TARGET_RE = /[^a-zA-Z0-9._:/[\]-]/;
  const VALID_HOST_OR_URL_RE = /^(?:https?:\/\/)?(?:\[[0-9a-fA-F:]+\]|[a-zA-Z0-9.-]+|::1)(?::(\d{1,5}))?(?:\/[a-zA-Z0-9._/-]*)?$/;

  const sanitizeTarget = (raw) => {
    const trimmed = (raw || "").trim();
    if (!trimmed) {
      return { value: "<authorized-target>", warning: "" };
    }

    if (UNSAFE_TARGET_RE.test(trimmed)) {
      return {
        value: "<authorized-target>",
        warning: "[!] Unsafe or shell characters blocked (only host/IP/http(s) URL allowed).",
      };
    }

    if (trimmed.includes("://") && !/^https?:\/\//i.test(trimmed)) {
      return {
        value: "<authorized-target>",
        warning: "[!] Only http:// or https:// schemes are supported.",
      };
    }

    const match = trimmed.match(VALID_HOST_OR_URL_RE);
    if (!match) {
      return {
        value: "<authorized-target>",
        warning: "[!] Invalid host or URL format.",
      };
    }

    if (match[1]) {
      const port = Number(match[1]);
      if (port < 1 || port > 65535) {
        return {
          value: "<authorized-target>",
          warning: "[!] Port must be between 1 and 65535.",
        };
      }
    }

    return { value: trimmed, warning: "" };
  };

  const updateCommand = () => {
    if (!generatedCmd) return;
    const { value: safeTarget, warning } = sanitizeTarget(targetInput?.value || "");

    if (targetHint) targetHint.textContent = warning;
    if (targetInput) targetInput.classList.toggle("is-invalid", Boolean(warning));

    const parts = ["wired-recon", "-t", safeTarget];

    const activeModules = Array.from(moduleChips)
      .filter((chip) => chip.classList.contains("is-active"))
      .map((chip) => chip.dataset.flag);

    if (activeModules.length > 0) {
      parts.push(...activeModules);
    }

    const conc = concurrencyRange ? Number(concurrencyRange.value) : 100;
    if (concurrencyVal) concurrencyVal.textContent = String(conc);
    if (conc !== 50) {
      parts.push("--concurrency", String(conc));
    }

    Array.from(extraChips)
      .filter((chip) => chip.classList.contains("is-active"))
      .forEach((chip) => parts.push(chip.dataset.extra));

    const fmt = formatSelect?.value || "none";
    if (fmt === "html") parts.push("-o", "report.html");
    if (fmt === "json") parts.push("-o", "report.json");
    if (fmt === "md") parts.push("-o", "report.md");

    generatedCmd.textContent = parts.join(" ");
  };

  moduleChips.forEach((chip) => {
    chip.addEventListener("click", () => {
      const flag = chip.dataset.flag;
      if (flag === "--all") {
        const willActivate = !chip.classList.contains("is-active");
        moduleChips.forEach((c) => c.classList.remove("is-active"));
        if (willActivate) chip.classList.add("is-active");
      } else {
        const allChip = document.querySelector('#module-chips .chip[data-flag="--all"]');
        if (allChip) allChip.classList.remove("is-active");
        chip.classList.toggle("is-active");
      }
      updateCommand();
    });
  });

  extraChips.forEach((chip) => {
    chip.addEventListener("click", () => {
      chip.classList.toggle("is-active");
      updateCommand();
    });
  });

  targetInput?.addEventListener("input", updateCommand);
  concurrencyRange?.addEventListener("input", updateCommand);
  formatSelect?.addEventListener("change", updateCommand);
  updateCommand();

  /* ------------------------------------------------------------------------
     4. Installation Tabs
     ------------------------------------------------------------------------ */
  const installTabs = document.querySelectorAll(".install-tab");
  const installPanes = document.querySelectorAll(".install-pane");

  installTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const target = tab.dataset.install;
      installTabs.forEach((t) => {
        t.classList.remove("is-active");
        t.setAttribute("aria-selected", "false");
      });
      installPanes.forEach((p) => {
        p.classList.toggle("is-active", p.dataset.pane === target);
      });
      tab.classList.add("is-active");
      tab.setAttribute("aria-selected", "true");
    });
  });

  /* ------------------------------------------------------------------------
     5. Copy-to-Clipboard Helpers
     ------------------------------------------------------------------------ */
  const copyText = async (text) => {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return;
    }
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    document.execCommand("copy");
    document.body.removeChild(ta);
  };

  document.querySelectorAll(".copy-trigger").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const directText = btn.dataset.copy;
      const targetId = btn.dataset.copyTarget;
      const textToCopy = directText || (targetId ? document.getElementById(targetId)?.textContent : "");
      if (!textToCopy) return;

      try {
        await copyText(textToCopy.trim());
        const badge = btn.querySelector(".copy-badge") || btn.querySelector("span") || btn;
        const original = badge.textContent;
        badge.textContent = "Copied ✓";
        setTimeout(() => {
          badge.textContent = original;
        }, 1600);
      } catch {
        // Ignore clipboard errors in restricted contexts
      }
    });
  });
})();
