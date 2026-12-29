from __future__ import annotations

UI_HTML = """<!DOCTYPE html>
<html lang="pt-BR" data-theme="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Alexandria — Segundo Cérebro MCP-First · by AuronForge</title>
  <link rel="icon" type="image/svg+xml" href="/brand/favicon.svg" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/brand/tokens.css" />
  <style>
    :root {
      --shell-topbar: #ffffff;
      --shell-sidebar: #f8fafc;
      --shell-bg: var(--alex-bg);
      --shell-surface: var(--alex-surface);
      --shell-surface-2: var(--alex-surface-elevated);
      --shell-border: var(--alex-border);
      --shell-border-bright: var(--alex-border-strong);
      --shell-fg: var(--alex-text);
      --shell-muted: var(--alex-text-muted);
      --shell-secondary: var(--alex-text-secondary);
      --shell-petrol: #0b3a50;
      --shell-action: #006b95;
      --shell-primary: #00a6e2;
      --shell-accent: #006b95;
      --shell-gold: #ffc400;
    }

    [data-theme="dark"] {
      --shell-topbar: #0d1116;
      --shell-sidebar: #131820;
      --shell-bg: #101419;
      --shell-surface: #171e26;
      --shell-surface-2: #1c2530;
      --shell-border: #253140;
      --shell-border-bright: #33465c;
      --shell-fg: #f5f6f8;
      --shell-muted: #8899ae;
      --shell-secondary: #b8c2ce;
      --shell-accent: #71d1f6;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    html, body {
      height: 100%;
      background: var(--shell-bg);
      color: var(--shell-fg);
      font-family: var(--alex-font-sans);
      font-size: 14px;
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }

    code, pre, .mono { font-family: var(--alex-font-mono); }
    .hidden { display: none !important; }

    /* APP SHELL */
    .app-shell {
      display: flex;
      flex-direction: column;
      height: 100vh;
      overflow: hidden;
    }

    /* TOPBAR (3-column balanced grid) */
    .topbar {
      height: 54px;
      background: var(--shell-topbar);
      border-bottom: 1px solid var(--shell-border);
      display: grid;
      grid-template-columns: 240px minmax(260px, 1fr) auto;
      align-items: center;
      padding: 0 18px;
      gap: 16px;
      flex-shrink: 0;
      z-index: 20;
    }

    .topbar-left, .topbar-right {
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .topbar-right { justify-content: flex-end; }

    .brand-lockup {
      display: flex;
      align-items: center;
      gap: 10px;
      text-decoration: none;
      color: inherit;
      cursor: pointer;
    }

    .brand-mark { width: 30px; height: 30px; display: block; flex-shrink: 0; }
    [data-theme="light"] .mark-dark { display: none; }
    [data-theme="dark"] .mark-light { display: none; }

    .brand-text { display: flex; flex-direction: column; }
    .brand-name {
      font-weight: 700;
      font-size: 16px;
      line-height: 1.05;
      letter-spacing: -0.04em;
      color: var(--shell-fg);
    }
    .brand-sub {
      font-size: 10px;
      font-weight: 500;
      color: var(--shell-muted);
      letter-spacing: 0.02em;
      display: flex;
      align-items: center;
      gap: 4px;
      margin-top: 2px;
    }
    .endorse-dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background: var(--shell-gold);
      display: inline-block;
      flex-shrink: 0;
    }

    .topbar-center {
      width: 100%;
      max-width: 520px;
      margin: 0 auto;
    }

    .search-box {
      display: flex;
      align-items: center;
      gap: 8px;
      background: var(--shell-surface);
      border: 1px solid var(--shell-border);
      border-radius: 8px;
      padding: 0 10px;
      height: 34px;
      transition: border-color 0.15s ease;
    }
    .search-box:focus-within { border-color: var(--shell-primary); }
    .search-box svg { width: 15px; height: 15px; color: var(--shell-muted); flex-shrink: 0; }
    .search-box input {
      flex: 1;
      min-width: 0;
      background: transparent;
      border: none;
      color: var(--shell-fg);
      font-family: var(--alex-font-sans);
      font-size: 12.5px;
      outline: none;
    }
    .search-box kbd {
      font-family: var(--alex-font-mono);
      font-size: 10.5px;
      color: var(--shell-muted);
      background: var(--shell-bg);
      border: 1px solid var(--shell-border);
      padding: 1px 6px;
      border-radius: 4px;
      flex-shrink: 0;
    }

    .status-pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-family: var(--alex-font-mono);
      font-size: 11px;
      color: var(--shell-accent);
      background: var(--alex-mcp-active-soft);
      border: 1px solid rgba(0, 166, 226, 0.3);
      padding: 4px 10px;
      border-radius: 999px;
      cursor: pointer;
    }
    .status-dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background: var(--shell-primary);
      box-shadow: 0 0 8px var(--shell-primary);
    }

    .icon-btn {
      width: 32px;
      height: 32px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      background: var(--shell-surface);
      border: 1px solid var(--shell-border);
      border-radius: 8px;
      color: var(--shell-secondary);
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .icon-btn:hover { border-color: var(--shell-primary); color: var(--shell-fg); }
    .icon-btn svg { width: 15px; height: 15px; }

    /* MAIN GRID */
    .main-grid {
      display: flex;
      flex: 1;
      min-height: 0;
      overflow: hidden;
    }

    .sidebar {
      width: 252px;
      background: var(--shell-sidebar);
      border-right: 1px solid var(--shell-border);
      display: flex;
      flex-direction: column;
      flex-shrink: 0;
      overflow: hidden;
    }

    .sidebar-scroll {
      flex: 1;
      overflow-y: auto;
      padding: 14px 12px;
    }

    .sidebar-section { margin-bottom: 18px; }
    .section-label-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 8px;
      margin-bottom: 6px;
    }
    .section-label {
      font-size: 10.5px;
      font-weight: 600;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--shell-muted);
    }
    .link-btn {
      background: transparent;
      border: none;
      color: var(--shell-accent);
      font-size: 11.5px;
      font-weight: 500;
      cursor: pointer;
    }
    .link-btn:hover { text-decoration: underline; }

    .nav-item {
      width: 100%;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 8px 10px;
      border-radius: 8px;
      background: transparent;
      border: 1px solid transparent;
      color: var(--shell-secondary);
      font-family: var(--alex-font-sans);
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      text-align: left;
      margin-bottom: 2px;
      transition: all 0.12s ease;
    }
    .nav-item:hover { background: var(--shell-surface-2); color: var(--shell-fg); }
    .nav-item.active {
      background: rgba(0, 166, 226, 0.12);
      border-color: rgba(0, 166, 226, 0.28);
      color: var(--shell-accent);
      font-weight: 600;
    }
    .nav-item-left { display: flex; align-items: center; gap: 9px; min-width: 0; }
    .nav-item-left svg { width: 15px; height: 15px; flex-shrink: 0; }
    .nav-item-left span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

    .kb-dot { width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; }
    .kb-dot.playbooks { background: #00a6e2; }
    .kb-dot.learnings { background: #ffc400; }
    .kb-dot.context { background: #71d1f6; }
    .kb-dot.faq { background: #10b981; }
    .kb-dot.obsidian { background: #a78bfa; }
    .kb-dot.mixed { background: #8899ae; }

    .sidebar-footer {
      height: 40px;
      padding: 0 14px;
      border-top: 1px solid var(--shell-border);
      display: flex;
      align-items: center;
      gap: 7px;
      font-size: 11.5px;
      color: var(--shell-muted);
      flex-shrink: 0;
    }
    .version-tag {
      margin-left: auto;
      font-family: var(--alex-font-mono);
      font-size: 10.5px;
      background: var(--shell-surface-2);
      border: 1px solid var(--shell-border);
      padding: 1px 6px;
      border-radius: 4px;
      color: var(--shell-secondary);
    }

    /* WORKSPACE */
    .workspace {
      flex: 1;
      min-width: 0;
      overflow-y: auto;
      padding: 22px 28px 56px;
    }
    .workspace-inner {
      width: 100%;
      max-width: 1120px;
      margin: 0 auto;
    }

    .page-head {
      display: flex;
      align-items: flex-end;
      justify-content: space-between;
      gap: 16px;
      margin-bottom: 18px;
      padding-bottom: 14px;
      border-bottom: 1px solid var(--shell-border);
      flex-wrap: wrap;
    }
    .page-head h1 {
      font-size: 20px;
      font-weight: 700;
      letter-spacing: -0.03em;
      line-height: 1.2;
      margin-top: 3px;
    }
    .page-head p {
      color: var(--shell-muted);
      font-size: 13px;
      margin-top: 4px;
    }
    .eyebrow {
      font-size: 10.5px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--shell-muted);
    }

    /* SYMMETRIC GRIDS (Strict min-width: 0 prevents blowout) */
    .grid-2col {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 16px;
      align-items: start;
    }
    .grid-create {
      display: grid;
      grid-template-columns: minmax(0, 1.45fr) minmax(0, 1fr);
      gap: 16px;
      align-items: start;
    }
    .grid-2col > *, .grid-create > * { min-width: 0; }

    .stat-grid {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 12px;
      margin-bottom: 16px;
    }
    .stat-grid > * { min-width: 0; }

    @media (max-width: 1024px) {
      .grid-2col, .grid-create { grid-template-columns: minmax(0, 1fr); }
      .stat-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .topbar { grid-template-columns: auto 1fr auto; }
    }
    @media (max-width: 760px) {
      .sidebar { width: 200px; }
      .workspace { padding: 16px; }
    }

    /* FILTER BAR */
    .filter-bar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      margin-bottom: 16px;
      flex-wrap: wrap;
    }
    .chip-group { display: flex; gap: 6px; flex-wrap: wrap; }
    .filter-chip {
      background: var(--shell-surface);
      border: 1px solid var(--shell-border);
      color: var(--shell-secondary);
      padding: 5px 12px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 500;
      cursor: pointer;
      transition: all 0.12s ease;
    }
    .filter-chip:hover { border-color: var(--shell-border-bright); color: var(--shell-fg); }
    .filter-chip.active {
      background: var(--shell-petrol);
      border-color: var(--shell-action);
      color: #71d1f6;
      font-weight: 600;
    }

    /* 5-ELEMENT PICKER (Equal height, symmetric 5-col desktop) */
    .element-picker {
      display: grid;
      grid-template-columns: repeat(5, minmax(0, 1fr));
      gap: 10px;
      margin-bottom: 16px;
    }
    @media (max-width: 1060px) { .element-picker { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
    @media (max-width: 680px) { .element-picker { grid-template-columns: repeat(2, minmax(0, 1fr)); } }

    .element-card {
      background: var(--shell-surface);
      border: 1px solid var(--shell-border);
      border-radius: 10px;
      padding: 12px 13px;
      text-align: left;
      cursor: pointer;
      color: var(--shell-fg);
      font-family: var(--alex-font-sans);
      display: flex;
      flex-direction: column;
      justify-content: flex-start;
      min-height: 88px;
      min-width: 0;
      transition: all 0.14s ease;
    }
    .element-card:hover { border-color: var(--shell-border-bright); background: var(--shell-surface-2); }
    .element-card.active {
      border-color: var(--shell-primary);
      background: rgba(0, 166, 226, 0.12);
      box-shadow: inset 0 0 0 1px rgba(0, 166, 226, 0.25);
    }
    .element-card-head {
      display: flex;
      align-items: center;
      gap: 7px;
      margin-bottom: 5px;
    }
    .element-card strong { font-size: 13px; line-height: 1.25; }
    .element-card small { display: block; font-size: 11px; color: var(--shell-muted); line-height: 1.38; }

    /* PANELS & 3-ZONE DOC CARDS */
    .panel {
      background: var(--shell-surface);
      border: 1px solid var(--shell-border);
      border-radius: 10px;
      padding: 16px 18px;
      margin-bottom: 16px;
      min-width: 0;
    }
    .panel-title {
      font-size: 14px;
      font-weight: 600;
      margin: 4px 0 12px;
      letter-spacing: -0.015em;
    }

    .doc-card {
      background: var(--shell-surface);
      border: 1px solid var(--shell-border);
      border-radius: 10px;
      margin-bottom: 12px;
      overflow: hidden;
      transition: border-color 0.15s ease;
    }
    .doc-card:hover { border-color: var(--shell-border-bright); }

    .doc-zone-head {
      padding: 14px 18px 10px;
    }
    .doc-top-meta {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      margin-bottom: 4px;
    }
    .doc-title {
      font-size: 15px;
      font-weight: 600;
      letter-spacing: -0.02em;
      margin: 2px 0 8px;
      line-height: 1.3;
    }
    .meta { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }

    .doc-zone-body {
      padding: 0 18px 12px;
    }
    .doc-body {
      white-space: pre-wrap;
      font-size: 13px;
      line-height: 1.62;
      color: var(--shell-secondary);
      background: var(--shell-bg);
      border: 1px solid var(--shell-border);
      padding: 12px 14px;
      border-radius: 8px;
      max-height: 220px;
      overflow-y: auto;
    }

    .doc-zone-footer {
      padding: 10px 18px;
      border-top: 1px solid var(--shell-border);
      background: rgba(0, 0, 0, 0.08);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
    }
    [data-theme="light"] .doc-zone-footer { background: var(--shell-bg); }

    /* PILLS */
    .pill {
      font-size: 11px;
      font-weight: 600;
      padding: 2px 8px;
      border-radius: 999px;
      background: var(--shell-surface-2);
      color: var(--shell-secondary);
      display: inline-flex;
      align-items: center;
      gap: 4px;
    }
    .pill.canonical { background: var(--alex-status-canonical-soft); color: var(--alex-status-canonical); }
    .pill.validated { background: var(--alex-status-validated-soft); color: var(--alex-status-validated); }
    .pill.draft { background: var(--alex-status-draft-soft); color: var(--alex-status-draft); }
    .pill.deprecated { background: var(--alex-status-deprecated-soft); color: var(--alex-status-deprecated); }
    .pill.kind-playbook { background: var(--alex-kind-playbook-soft); color: var(--alex-kind-playbook); font-family: var(--alex-font-mono); }
    .pill.kind-learning { background: var(--alex-kind-learning-soft); color: var(--alex-kind-learning); font-family: var(--alex-font-mono); }
    .pill.kind-app_context { background: var(--alex-kind-reference-soft); color: var(--alex-kind-reference); font-family: var(--alex-font-mono); }
    .pill.kind-reference { background: var(--alex-kind-reference-soft); color: var(--alex-kind-reference); font-family: var(--alex-font-mono); }
    .pill.kind-faq { background: var(--alex-kind-faq-soft); color: var(--alex-kind-faq); font-family: var(--alex-font-mono); }

    .wikilink-chip {
      font-family: var(--alex-font-mono);
      font-size: 11px;
      padding: 2px 7px;
      border-radius: 5px;
      background: var(--alex-wikilink-bg);
      color: var(--alex-wikilink);
      cursor: pointer;
    }
    .wikilink-chip:hover { text-decoration: underline; }

    /* BUTTONS */
    .btn-primary {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      background: var(--shell-primary);
      color: #082a3a;
      border: none;
      padding: 7px 14px;
      border-radius: 8px;
      font-family: var(--alex-font-sans);
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
      white-space: nowrap;
    }
    .btn-primary:hover { background: #71d1f6; }
    .btn-primary svg, .btn-ghost svg { width: 14px; height: 14px; }

    .btn-ghost {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 5px;
      background: var(--shell-surface-2);
      color: var(--shell-secondary);
      border: 1px solid var(--shell-border);
      padding: 5px 10px;
      border-radius: 7px;
      font-family: var(--alex-font-sans);
      font-size: 11.5px;
      font-weight: 500;
      cursor: pointer;
      white-space: nowrap;
      transition: all 0.12s ease;
    }
    .btn-ghost:hover { border-color: var(--shell-primary); color: var(--shell-fg); }

    /* FORMS */
    .row { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
    .form-grid-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
    @media (max-width: 640px) { .form-grid-2 { grid-template-columns: 1fr; } }

    .form-group { margin-bottom: 12px; min-width: 0; }
    .form-group label { display: block; font-size: 12px; font-weight: 600; color: var(--shell-secondary); margin-bottom: 5px; }
    .field {
      width: 100%;
      background: var(--shell-bg);
      color: var(--shell-fg);
      border: 1px solid var(--shell-border);
      border-radius: 8px;
      padding: 8px 11px;
      font-family: var(--alex-font-sans);
      font-size: 13px;
      outline: none;
    }
    .field:focus { border-color: var(--shell-primary); }
    textarea.field { min-height: 150px; resize: vertical; font-family: var(--alex-font-mono); font-size: 12.5px; }

    .alert { padding: 10px 12px; border-radius: 8px; margin-top: 10px; font-size: 12.5px; word-break: break-word; }
    .alert.ok { background: var(--alex-status-canonical-soft); border: 1px solid var(--alex-status-canonical); color: var(--alex-status-canonical); }
    .alert.err { background: var(--alex-status-blocked-soft); border: 1px solid var(--alex-status-blocked); color: var(--alex-status-blocked); }

    pre.code {
      background: #0b0e13;
      border: 1px solid var(--shell-border);
      border-radius: 8px;
      padding: 12px 14px;
      max-height: 340px;
      overflow: auto;
      font-size: 11.5px;
      line-height: 1.5;
      color: #a9e4ff;
      white-space: pre;
      max-width: 100%;
    }

    .stat {
      background: var(--shell-surface);
      border: 1px solid var(--shell-border);
      border-radius: 10px;
      padding: 14px 16px;
    }
    .stat strong { display: block; font-size: 22px; font-family: var(--alex-font-mono); letter-spacing: -0.03em; }
    .stat span { color: var(--shell-muted); font-size: 12px; }

    .gap-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      padding: 10px 12px;
      border: 1px solid var(--shell-border);
      border-radius: 8px;
      background: var(--shell-bg);
      margin-bottom: 8px;
      min-width: 0;
    }
    .gap-row > div { min-width: 0; flex: 1; }

    .empty-state {
      text-align: center;
      padding: 36px 24px;
      border: 1px dashed var(--shell-border-bright);
      border-radius: 10px;
      background-color: var(--shell-surface);
    }
    .empty-state h3 { font-size: 15px; margin-bottom: 6px; }
    .empty-state p { color: var(--shell-muted); font-size: 13px; margin-bottom: 14px; }

    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(10, 13, 18, 0.72);
      backdrop-filter: blur(4px);
      z-index: 50;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }

    /* TOAST */
    .toast {
      position: fixed;
      right: 20px;
      bottom: 20px;
      z-index: 60;
      background: var(--shell-petrol);
      color: #eaf8ff;
      border: 1px solid var(--shell-primary);
      border-radius: 8px;
      padding: 10px 14px;
      font-size: 12.5px;
      font-weight: 500;
      box-shadow: 0 10px 28px rgba(0, 0, 0, 0.35);
      transition: opacity 0.2s ease;
    }
  </style>
</head>
<body>
  <div class="app-shell">
    <!-- TOPBAR -->
    <header class="topbar">
      <div class="topbar-left">
        <div class="brand-lockup" onclick="showView('explore')">
          <img class="brand-mark mark-dark" src="/brand/mark-dark.svg" alt="Alexandria Pharos Codex" />
          <img class="brand-mark mark-light" src="/brand/mark-light.svg" alt="Alexandria Pharos Codex" />
          <div class="brand-text">
            <span class="brand-name">Alexandria</span>
            <span class="brand-sub"><span class="endorse-dot"></span>by AuronForge</span>
          </div>
        </div>
      </div>

      <div class="topbar-center">
        <div class="search-box">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
          <input id="search-q" placeholder="Buscar playbooks, notas, contextos, Obsidian ou FAQs..." autocomplete="off" onkeydown="if(event.key==='Enter'){ showView('explore'); runSearch(); }" />
          <kbd>Ctrl K</kbd>
        </div>
      </div>

      <div class="topbar-right">
        <button class="status-pill" onclick="showView('mcp')" title="Servidor MCP ativo (stdio + Streamable HTTP)">
          <span class="status-dot"></span>MCP:live
        </button>
        <button class="btn-primary" onclick="openCreateElement('playbook')">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M12 5v14M5 12h14"/></svg>
          Novo
        </button>
        <button class="icon-btn" onclick="syncAll()" title="Sincronizar Knowledge Bases & Obsidian">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12a9 9 0 0 0-9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/><path d="M3 12a9 9 0 0 0 9 9 9.75 9.75 0 0 0 6.74-2.74L21 16"/><path d="M16 16h5v5"/></svg>
        </button>
        <button id="theme-btn" class="icon-btn" onclick="toggleTheme()" title="Alternar tema Claro / Escuro">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>
        </button>
      </div>
    </header>

    <div class="main-grid">
      <!-- SIDEBAR -->
      <aside class="sidebar">
        <div class="sidebar-scroll">
          <div class="sidebar-section">
            <div class="section-label-row"><span class="section-label">Navegação</span></div>
            <button class="nav-item active" data-view="explore" onclick="showView('explore')">
              <span class="nav-item-left">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>
                <span>Biblioteca</span>
              </span>
            </button>
            <button class="nav-item" data-view="inbox" onclick="showView('inbox')">
              <span class="nav-item-left">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><polyline points="22 12 16 12 14 15 10 15 8 12 2 12"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/></svg>
                <span>Inbox de Curadoria</span>
              </span>
              <span id="draft-badge" class="pill draft">0</span>
            </button>
            <button class="nav-item" data-view="obsidian" onclick="showView('obsidian')">
              <span class="nav-item-left">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>
                <span>Obsidian Vault</span>
              </span>
            </button>
            <button class="nav-item" data-view="mcp" onclick="showView('mcp')">
              <span class="nav-item-left">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M15 2v2M15 20v2M2 15h2M2 9h2M20 15h2M20 9h2M9 2v2M9 20v2"/></svg>
                <span>MCP &amp; Tokens</span>
              </span>
            </button>
            <button class="nav-item" data-view="doctor" onclick="showView('doctor')">
              <span class="nav-item-left">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>
                <span>Telemetria &amp; Saúde</span>
              </span>
            </button>
          </div>

          <div class="sidebar-section">
            <div class="section-label-row">
              <span class="section-label">Espaços de Projetos</span>
              <button class="link-btn" onclick="openProjectSpaceModal()">+ Novo</button>
            </div>
            <div id="projects-list"></div>
          </div>

          <div class="sidebar-section">
            <div class="section-label-row">
              <span class="section-label">Bases de Conhecimento</span>
              <button class="link-btn" onclick="openCreateElement('knowledge_base')">+ Nova</button>
            </div>
            <div id="kb-list"></div>
          </div>
        </div>

        <footer class="sidebar-footer">
          <span class="endorse-dot"></span>
          <span>by AuronForge</span>
          <span class="version-tag">v1.0.0</span>
        </footer>
      </aside>

      <!-- WORKSPACE -->
      <main class="workspace">
        <div class="workspace-inner">
          <!-- VIEW: EXPLORE -->
          <section id="view-explore">
            <div class="page-head">
              <div>
                <span class="eyebrow">AuronForge AI Hub · Memória &amp; Contexto</span>
                <h1 id="explore-heading">Biblioteca de Conhecimento</h1>
                <p>Conhecimento preservado. Luz para cada decisão.</p>
              </div>
              <button class="btn-primary" onclick="openCreateElement('playbook')">+ Novo Elemento</button>
            </div>

            <div class="filter-bar">
              <div class="chip-group" id="type-chips">
                <button class="filter-chip active" onclick="setTypeFilter('', this)">Todos</button>
                <button class="filter-chip" onclick="setTypeFilter('playbook', this)">Playbooks</button>
                <button class="filter-chip" onclick="setTypeFilter('learning', this)">Notas de Aprendizado</button>
                <button class="filter-chip" onclick="setTypeFilter('app_context', this)">Contextos de Aplicações</button>
                <button class="filter-chip" onclick="setTypeFilter('faq', this)">FAQs</button>
                <button class="filter-chip" onclick="setTypeFilter('reference', this)">Obsidian / Ref</button>
              </div>
              <span id="results-count" class="eyebrow mono"></span>
            </div>

            <div id="results"></div>
          </section>

          <!-- VIEW: INBOX -->
          <section id="view-inbox" class="hidden">
            <div class="page-head">
              <div>
                <span class="eyebrow">Ciclo Anti-Entropia</span>
                <h1>Inbox de Curadoria</h1>
                <p>Revise propostas de atualização de playbooks (diff) e rascunhos capturados por agentes MCP.</p>
              </div>
              <button class="btn-ghost" onclick="loadInbox()">Atualizar</button>
            </div>
            <div id="proposals-list" style="margin-bottom:18px;"></div>
            <div id="inbox-list"></div>
          </section>

          <!-- VIEW: OBSIDIAN -->
          <section id="view-obsidian" class="hidden">
            <div class="page-head">
              <div>
                <span class="eyebrow">Second Brain · Obsidian-Native</span>
                <h1>Configurar Obsidian Vault</h1>
                <p>Detecte automaticamente seus Vaults locais ou conecte uma pasta Markdown com controle de leitura/escrita.</p>
              </div>
              <button class="btn-ghost" onclick="loadObsidian()">Redetectar Vaults</button>
            </div>

            <div class="grid-2col">
              <div>
                <div class="panel">
                  <span class="eyebrow">Auto-Descoberta Local</span>
                  <div class="panel-title">Vaults Detectados no Obsidian</div>
                  <div id="obs-discovered"></div>
                </div>
                <div class="panel">
                  <span class="eyebrow">Ativos na Alexandria</span>
                  <div class="panel-title">Obsidian Conectados</div>
                  <div id="obs-connected"></div>
                </div>
              </div>

              <div class="panel">
                <span class="eyebrow">Conexão &amp; Permissões</span>
                <div class="panel-title">Conectar / Configurar Vault</div>
                <div class="form-group">
                  <label>Caminho da pasta do Vault</label>
                  <div class="row">
                    <input id="obs-path" class="field mono" placeholder="C:/Users/seu-usuario/Documents/MeuVault" style="flex:1;min-width:0;" />
                    <button class="btn-ghost" onclick="inspectObsidianVault()">Inspecionar</button>
                  </div>
                </div>
                <div id="obs-inspect-result" style="margin-bottom:10px;"></div>
                <div class="form-grid-2">
                  <div class="form-group"><label>Nome</label><input id="obs-name" class="field" placeholder="Obsidian Pessoal" /></div>
                  <div class="form-group"><label>Slug (kb://...)</label><input id="obs-slug" class="field mono" placeholder="obsidian-pessoal" /></div>
                </div>
                <div class="form-grid-2">
                  <div class="form-group">
                    <label>Modo de Acesso</label>
                    <select id="obs-mode" class="field" onchange="toggleObsInboxField()">
                      <option value="readonly">Somente Leitura (Seguro)</option>
                      <option value="readwrite">Leitura &amp; Escrita (Subpasta Inbox)</option>
                    </select>
                  </div>
                  <div id="obs-inbox-wrap" class="form-group hidden">
                    <label>Subpasta Inbox</label>
                    <input id="obs-inbox" class="field mono" value="_alexandria-inbox" />
                  </div>
                </div>
                <div class="form-group">
                  <label>Pastas Ignoradas (separadas por vírgula)</label>
                  <input id="obs-ignore" class="field mono" value=".obsidian, .trash, .git, templates" />
                </div>
                <button class="btn-primary" onclick="saveObsidianVault()">Salvar &amp; Sincronizar Vault</button>
                <div id="obs-save-feedback"></div>
              </div>
            </div>
          </section>

          <!-- VIEW: CREATE (Symmetric 5-Element Picker + Balanced 2-Column Workspace) -->
          <section id="view-create" class="hidden">
            <div class="page-head">
              <div>
                <span class="eyebrow">Criação Estruturada · Secret Scanner Ativo</span>
                <h1>Criar Novo Elemento</h1>
                <p>Selecione um dos 5 elementos da Alexandria. O arquivo é salvo em Markdown Obsidian-Native e indexado imediatamente.</p>
              </div>
            </div>

            <div class="element-picker" id="element-picker">
              <button class="element-card active" data-el="playbook" onclick="selectCreateElement('playbook')">
                <div class="element-card-head"><span class="kb-dot playbooks"></span><strong>Playbook</strong></div>
                <small>Procedimentos vivos, checklists e runbooks</small>
              </button>
              <button class="element-card" data-el="knowledge_base" onclick="selectCreateElement('knowledge_base')">
                <div class="element-card-head"><span class="kb-dot obsidian"></span><strong>Base de Conhecimento</strong></div>
                <small>Repositório temático montável em projetos</small>
              </button>
              <button class="element-card" data-el="learning" onclick="selectCreateElement('learning')">
                <div class="element-card-head"><span class="kb-dot learnings"></span><strong>Nota de Aprendizado</strong></div>
                <small>ADRs, bugfixes, padrões e gotchas</small>
              </button>
              <button class="element-card" data-el="app_context" onclick="selectCreateElement('app_context')">
                <div class="element-card-head"><span class="kb-dot context"></span><strong>Contexto de Aplicação</strong></div>
                <small>Arquitetura, domínio e regras para IAs</small>
              </button>
              <button class="element-card" data-el="faq" onclick="selectCreateElement('faq')">
                <div class="element-card-head"><span class="kb-dot faq"></span><strong>FAQ</strong></div>
                <small>Dúvidas do usuário e respostas canônicas</small>
              </button>
            </div>

            <div class="grid-create">
              <div>
                <!-- Form A: Base de Conhecimento -->
                <div id="create-kb-form" class="panel hidden">
                  <span class="eyebrow">Nova Base de Conhecimento (kb://...)</span>
                  <div class="panel-title">Detalhes da Base de Conhecimento</div>
                  <div class="form-grid-2">
                    <div class="form-group"><label>Nome da Base</label><input id="new-kb-name" class="field" placeholder="Ex.: Contexto Pagamentos" oninput="autoFillKbSlug(); updateCreatePreview();" /></div>
                    <div class="form-group"><label>Slug (kb://...)</label><input id="new-kb-slug" class="field mono" placeholder="contexto-pagamentos" oninput="updateCreatePreview()" /></div>
                  </div>
                  <div class="form-grid-2">
                    <div class="form-group">
                      <label>Categoria Principal</label>
                      <select id="new-kb-kind" class="field" onchange="updateCreatePreview()">
                        <option value="mixed">Mista (Todos os tipos)</option>
                        <option value="playbooks">Playbooks</option>
                        <option value="learnings">Notas de Aprendizado</option>
                        <option value="context">Contextos de Aplicações</option>
                        <option value="faq">FAQs</option>
                      </select>
                    </div>
                    <div class="form-group"><label>Descrição</label><input id="new-kb-desc" class="field" placeholder="Para que serve esta Base?" oninput="updateCreatePreview()" /></div>
                  </div>
                  <button class="btn-primary" onclick="createKnowledgeBase()">Criar Base de Conhecimento</button>
                  <div id="create-kb-feedback"></div>
                </div>

                <!-- Form B: Documento -->
                <div id="create-doc-form" class="panel">
                  <input type="hidden" id="new-type" value="playbook" />
                  <div class="form-grid-2">
                    <div class="form-group"><label>Base de Conhecimento (Destino)</label><select id="new-kb" class="field" onchange="updateCreatePreview()"></select></div>
                    <div id="wrap-new-project" class="form-group hidden"><label>Aplicação / Projeto (opcional)</label><input id="new-project" class="field mono" placeholder="ex: ultron, minerva, checkout-api" oninput="updateCreatePreview()" /></div>
                    <div id="wrap-new-subtype" class="form-group hidden">
                      <label>Subtipo de Aprendizado</label>
                      <select id="new-subtype" class="field" onchange="updateCreatePreview()">
                        <option value="pattern">pattern (Padrão)</option>
                        <option value="decision">decision (ADR / Decisão)</option>
                        <option value="bugfix">bugfix (Bug Resolvido)</option>
                        <option value="antipattern">antipattern (Antipadrão)</option>
                        <option value="gotcha">gotcha (Pegadinha / Alerta)</option>
                      </select>
                    </div>
                  </div>
                  <div class="form-group"><label id="label-new-title">Título do Playbook</label><input id="new-title" class="field" placeholder="Ex.: Playbook de Deploy Zero-Downtime" oninput="updateCreatePreview()" /></div>
                  <div id="wrap-new-questions" class="form-group hidden">
                    <label>Variações comuns da pergunta (uma por linha, opcional)</label>
                    <textarea id="new-questions" class="field" style="min-height:72px;" placeholder="como sincronizar obsidian&#10;integrar vault do obsidian" oninput="updateCreatePreview()"></textarea>
                  </div>
                  <div class="form-group"><label>Tags / Stack (separadas por vírgula)</label><input id="new-tags" class="field mono" placeholder="arquitetura, python, mcp, deploy" oninput="updateCreatePreview()" /></div>
                  <div class="form-group"><label>Conteúdo Markdown (aceita [[wikilinks]] e #tags)</label><textarea id="new-body" class="field" placeholder="Descreva contexto, passos, regras de negócio ou solução..." oninput="updateCreatePreview()"></textarea></div>
                  <div class="row">
                    <button class="btn-primary" onclick="createDoc(false)">Salvar como Draft</button>
                    <button id="force-save-btn" class="btn-ghost hidden" onclick="createDoc(true)">Salvar mesmo assim</button>
                  </div>
                  <div id="create-feedback"></div>
                </div>
              </div>

              <!-- Live Preview & Guide Sidebar (balances the 2-column grid cleanly) -->
              <div class="panel">
                <span class="eyebrow">Obsidian-Native · Preview ao Vivo</span>
                <div class="panel-title">Arquivo Markdown Gerado</div>
                <pre id="create-preview" class="code" style="min-height:220px;"></pre>
                <div style="margin-top:12px;font-size:12px;color:var(--shell-muted);line-height:1.55;">
                  <strong style="color:var(--shell-secondary);display:block;margin-bottom:4px;">Boas práticas da Alexandria:</strong>
                  · Use <code>[[Título da Nota]]</code> para criar links e backlinks automáticos.<br/>
                  · O <strong>Secret Scanner</strong> bloqueia tokens, senhas e chaves privadas.<br/>
                  · Novos registros entram como <code>○ draft</code> na <strong>Inbox de Curadoria</strong>.
                </div>
              </div>
            </div>
          </section>

          <!-- VIEW: MCP & TOKENS -->
          <section id="view-mcp" class="hidden">
            <div class="page-head">
              <div>
                <span class="eyebrow">Protocolo MCP Nativo · stdio + Streamable HTTP</span>
                <h1>MCP &amp; Tokens de Acesso</h1>
                <p>Compartilhe seletivamente suas Knowledge Bases com colegas ou agentes usando tokens Bearer por KB.</p>
              </div>
            </div>
            <div class="grid-2col">
              <div class="panel">
                <span class="eyebrow">Escopo por Knowledge Base</span>
                <div class="panel-title">Tokens Bearer (Streamable HTTP)</div>
                <div class="form-group"><label>Nome do Token</label><input id="tok-name" class="field" placeholder="Ex.: Colega João / Agente Ultron" /></div>
                <div class="form-grid-2">
                  <div class="form-group"><label>KBs Permitidas</label><input id="tok-kbs" class="field mono" value="playbooks,faqs,context" placeholder="playbooks,faqs ou *" /></div>
                  <div class="form-group">
                    <label>Permissões</label>
                    <select id="tok-perms" class="field">
                      <option value="read">Somente Leitura (Seguro p/ compartilhar)</option>
                      <option value="read,write">Leitura + Escrita</option>
                    </select>
                  </div>
                </div>
                <div class="row">
                  <button class="btn-primary" onclick="createToken()">Gerar Token</button>
                  <button class="btn-ghost" onclick="copyMcpConfigSnippet()">Copiar mcp_config.json</button>
                </div>
                <div id="tok-created"></div>
                <div id="tok-list" style="margin-top:14px;"></div>
              </div>

              <div class="panel">
                <span class="eyebrow">JSON-RPC 2.0 ao Vivo</span>
                <div class="panel-title">Playground MCP</div>
                <div class="form-group">
                  <label>Authorization Bearer (opcional — teste isolamento de KB)</label>
                  <input id="mcp-bearer" class="field mono" placeholder="alx_... (vazio = acesso local completo)" />
                </div>
                <div class="row" style="margin-bottom:12px;">
                  <button class="btn-ghost mono" onclick="callMcpPreset('tools/list', {})">tools/list</button>
                  <button class="btn-ghost mono" onclick="callMcpPreset('resources/list', {})">resources/list</button>
                  <button class="btn-ghost mono" onclick="callMcpPreset('tools/call', {name:'list_knowledge_bases', arguments:{}})">list_kbs</button>
                  <button class="btn-ghost mono" onclick="callMcpPreset('tools/call', {name:'get_project_briefing', arguments:{project:'alexandria-demo'}})">briefing</button>
                  <button class="btn-ghost mono" onclick="callMcpPreset('tools/call', {name:'answer_faq', arguments:{question:'como conectar obsidian'}})">answer_faq</button>
                </div>
                <pre id="mcp-output" class="code">Selecione uma chamada MCP acima para inspecionar o JSON-RPC...</pre>
              </div>
            </div>
          </section>

          <!-- VIEW: TELEMETRIA & SAÚDE -->
          <section id="view-doctor" class="hidden">
            <div class="page-head">
              <div>
                <span class="eyebrow">Observabilidade &amp; Anti-Entropia</span>
                <h1>Telemetria &amp; Saúde da Base</h1>
                <p>Acompanhe Top Hits, taxa de resolução de buscas, alertas de revisão e lacunas de dúvidas.</p>
              </div>
              <button class="btn-ghost" onclick="loadDoctor()">Atualizar</button>
            </div>
            <div id="doctor-content"></div>
          </section>
        </div>
      </main>
    </div>
  </div>

  <!-- MODAL DE EDIÇÃO -->
  <div id="edit-modal" class="modal-backdrop hidden" onclick="if(event.target===this) closeEditModal()">
    <div class="panel" style="width:100%;max-width:740px;margin:0;">
      <div class="row" style="justify-content:space-between;margin-bottom:12px;">
        <div>
          <span class="eyebrow mono" id="edit-doc-id"></span>
          <h3 style="margin-top:2px;">Editar Documento</h3>
        </div>
        <button class="btn-ghost" onclick="closeEditModal()">Fechar</button>
      </div>
      <div class="form-group"><label>Título</label><input id="edit-title" class="field" /></div>
      <div class="form-group"><label>Tags (vírgula)</label><input id="edit-tags" class="field mono" /></div>
      <div class="form-group"><label>Conteúdo Markdown</label><textarea id="edit-body" class="field" style="min-height:200px;"></textarea></div>
      <div class="row">
        <button class="btn-primary" onclick="saveEdit()">Salvar Nova Versão</button>
        <button class="btn-ghost" onclick="closeEditModal()">Cancelar</button>
      </div>
      <div id="edit-feedback"></div>
    </div>
  </div>

  <!-- MODAL: NOVO ESPAÇO DE PROJETO -->
  <div id="project-modal" class="modal-backdrop hidden" onclick="if(event.target===this) closeProjectSpaceModal()">
    <div class="panel" style="width:100%;max-width:560px;margin:0;">
      <div class="row" style="justify-content:space-between;margin-bottom:12px;">
        <div>
          <span class="eyebrow">Project Space · KB Dedicada Automática</span>
          <h3 style="margin-top:2px;">Novo Espaço de Projeto</h3>
        </div>
        <button class="btn-ghost" onclick="closeProjectSpaceModal()">Fechar</button>
      </div>
      <div class="form-grid-2">
        <div class="form-group"><label>Nome do Projeto</label><input id="proj-name" class="field" placeholder="Ex.: Checkout API" oninput="document.getElementById('proj-id').value=slugifyClient(this.value)" /></div>
        <div class="form-group"><label>ID / Slug do Espaço</label><input id="proj-id" class="field mono" placeholder="checkout-api" /></div>
      </div>
      <div class="form-group"><label>Stack / Tecnologias (vírgula)</label><input id="proj-stack" class="field mono" placeholder="python, nextjs, postgres" /></div>
      <div class="form-group"><label>Descrição</label><input id="proj-desc" class="field" placeholder="Base de conhecimento e contextos da aplicação..." /></div>
      <div class="row">
        <button class="btn-primary" onclick="createProjectSpace()">Criar Espaço + KB</button>
        <button class="btn-ghost" onclick="closeProjectSpaceModal()">Cancelar</button>
      </div>
      <div id="proj-feedback"></div>
    </div>
  </div>

  <div id="toast" class="toast hidden"></div>

  <script>
    let selectedKb = "";
    let selectedProject = "";
    let selectedType = "";
    let currentCreateElement = "playbook";

    function showToast(msg) {
      const el = document.getElementById("toast");
      el.textContent = msg;
      el.classList.remove("hidden");
      clearTimeout(window.__toastTimer);
      window.__toastTimer = setTimeout(() => el.classList.add("hidden"), 2600);
    }

    function applyTheme(theme) {
      document.documentElement.setAttribute("data-theme", theme);
      localStorage.setItem("alexandria-theme", theme);
    }
    function toggleTheme() {
      const current = document.documentElement.getAttribute("data-theme") || "dark";
      applyTheme(current === "dark" ? "light" : "dark");
    }
    applyTheme(localStorage.getItem("alexandria-theme") || "dark");

    document.addEventListener("keydown", (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        document.getElementById("search-q").focus();
      } else if (e.key === "Escape") {
        closeEditModal();
        closeProjectSpaceModal();
      }
    });

    function showView(name) {
      document.querySelectorAll(".workspace-inner > section").forEach(s => s.classList.add("hidden"));
      document.getElementById("view-" + name).classList.remove("hidden");
      document.querySelectorAll(".nav-item[data-view]").forEach(b => {
        b.classList.toggle("active", b.getAttribute("data-view") === name);
      });
      if (name === "doctor") loadDoctor();
      if (name === "inbox") loadInbox();
      if (name === "mcp") loadTokens();
      if (name === "obsidian") loadObsidian();
      if (name === "create") updateCreatePreview();
    }

    function setTypeFilter(type, btn) {
      selectedType = type;
      document.querySelectorAll("#type-chips .filter-chip").forEach(c => c.classList.remove("active"));
      if (btn) btn.classList.add("active");
      runSearch();
    }

    function statusLabel(status) {
      const map = { canonical: "◆ canonical", validated: "✓ validated", draft: "○ draft", deprecated: "✕ deprecated" };
      return map[status] || status;
    }

    async function loadKbs() {
      const res = await fetch("/api/kbs");
      const data = await res.json();
      const list = document.getElementById("kb-list");
      const select = document.getElementById("new-kb");
      list.innerHTML = `<button class="nav-item ${selectedKb === "" ? "active" : ""}" onclick="selectKb('')">
        <span class="nav-item-left"><span class="kb-dot mixed"></span><span>Todas as Bases</span></span>
      </button>`;
      select.innerHTML = "";
      data.knowledgeBases.forEach(kb => {
        list.innerHTML += `<button class="nav-item ${selectedKb === kb.slug ? "active" : ""}" onclick="selectKb('${kb.slug}')">
          <span class="nav-item-left"><span class="kb-dot ${escapeHtml(kb.kind)}"></span><span>${escapeHtml(kb.name)}</span></span>
        </button>`;
        if (!kb.readOnly) {
          select.innerHTML += `<option value="${escapeHtml(kb.slug)}">${escapeHtml(kb.name)} (kb://${escapeHtml(kb.slug)})</option>`;
        }
      });
    }

    function selectKb(slug) {
      selectedKb = slug;
      selectedProject = "";
      document.getElementById("explore-heading").textContent = slug ? ("kb://" + slug) : "Biblioteca de Conhecimento";
      showView("explore");
      loadKbs();
      loadProjects();
      runSearch();
    }

    async function loadProjects() {
      const res = await fetch("/api/projects");
      const projects = (await res.json()).projects || [];
      const container = document.getElementById("projects-list");
      container.innerHTML = projects.length
        ? projects.map(p => `
            <button class="nav-item ${selectedProject === p.id ? "active" : ""}" onclick="selectProject('${escapeHtml(p.id)}', '${escapeHtml(p.name).replace(/'/g, "\\'")}')">
              <span class="nav-item-left"><span class="kb-dot context"></span><span>${escapeHtml(p.name)}</span></span>
            </button>
          `).join("")
        : `<div style="padding:4px 10px;font-size:11.5px;color:var(--shell-muted);">Nenhum espaço ainda</div>`;
    }

    function selectProject(projectId, projectName) {
      selectedProject = projectId;
      selectedKb = "";
      document.getElementById("explore-heading").textContent = "Espaço · " + (projectName || projectId);
      showView("explore");
      loadKbs();
      loadProjects();
      runSearch();
    }

    function openProjectSpaceModal() {
      document.getElementById("proj-feedback").innerHTML = "";
      document.getElementById("project-modal").classList.remove("hidden");
    }
    function closeProjectSpaceModal() {
      document.getElementById("project-modal").classList.add("hidden");
    }
    async function createProjectSpace() {
      const fb = document.getElementById("proj-feedback");
      const name = document.getElementById("proj-name").value.trim();
      const project = document.getElementById("proj-id").value.trim().toLowerCase();
      const stack = document.getElementById("proj-stack").value.split(",").map(s => s.trim()).filter(Boolean);
      const description = document.getElementById("proj-desc").value.trim();
      if (!name || !project) {
        fb.innerHTML = `<div class="alert err">Informe o nome e o ID do Espaço de Projeto.</div>`;
        return;
      }
      const res = await fetch("/api/projects", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ project, name, stack, description })
      });
      const data = await res.json();
      if (!res.ok) { fb.innerHTML = `<div class="alert err">${escapeHtml(data.error)}</div>`; return; }
      closeProjectSpaceModal();
      document.getElementById("proj-name").value = "";
      document.getElementById("proj-id").value = "";
      document.getElementById("proj-stack").value = "";
      document.getElementById("proj-desc").value = "";
      showToast("Espaço " + name + " criado com kb://" + project);
      await loadKbs();
      await loadProjects();
      selectProject(project, name);
    }

    function searchByWikilink(title) {
      document.getElementById("search-q").value = title;
      showView("explore");
      runSearch();
    }

    function openCreateElement(el) {
      showView("create");
      selectCreateElement(el);
    }

    function selectCreateElement(el) {
      currentCreateElement = el;
      document.querySelectorAll("#element-picker .element-card").forEach(c => {
        c.classList.toggle("active", c.getAttribute("data-el") === el);
      });
      const isKb = el === "knowledge_base";
      document.getElementById("create-kb-form").classList.toggle("hidden", !isKb);
      document.getElementById("create-doc-form").classList.toggle("hidden", isKb);
      if (!isKb) {
        document.getElementById("new-type").value = el;
        document.getElementById("wrap-new-project").classList.toggle("hidden", el !== "app_context" && el !== "learning");
        document.getElementById("wrap-new-subtype").classList.toggle("hidden", el !== "learning");
        document.getElementById("wrap-new-questions").classList.toggle("hidden", el !== "faq");

        const defaults = {
          playbook: { kb: "playbooks", label: "Título do Playbook", ph: "Ex.: Playbook de Deploy Zero-Downtime" },
          learning: { kb: "learnings", label: "Título da Nota de Aprendizado", ph: "Ex.: Fechar conexões SQLite no Windows" },
          app_context: { kb: "context", label: "Título do Contexto de Aplicação", ph: "Ex.: Arquitetura e Regras de Negócio — Checkout API" },
          faq: { kb: "faqs", label: "Pergunta Principal (FAQ)", ph: "Ex.: Como conectar meu Vault do Obsidian?" },
        };
        const cfg = defaults[el] || defaults.playbook;
        const kbSel = document.getElementById("new-kb");
        if ([...kbSel.options].some(o => o.value === cfg.kb)) kbSel.value = cfg.kb;
        document.getElementById("label-new-title").textContent = cfg.label;
        document.getElementById("new-title").placeholder = cfg.ph;
      }
      updateCreatePreview();
    }

    function updateCreatePreview() {
      const pre = document.getElementById("create-preview");
      if (!pre) return;
      if (currentCreateElement === "knowledge_base") {
        const name = document.getElementById("new-kb-name").value.trim() || "Minha Base";
        const slug = document.getElementById("new-kb-slug").value.trim() || "minha-base";
        const kind = document.getElementById("new-kb-kind").value;
        const desc = document.getElementById("new-kb-desc").value.trim() || "Descrição da Base de Conhecimento";
        pre.textContent = JSON.stringify({ slug, name, kind, path: "knowledge-bases/" + slug, description: desc, readOnly: false }, null, 2);
        return;
      }
      const type = document.getElementById("new-type").value;
      const kb = document.getElementById("new-kb").value || "playbooks";
      const title = document.getElementById("new-title").value.trim() || "Título do Documento";
      const project = document.getElementById("new-project").value.trim();
      const tags = document.getElementById("new-tags").value.split(",").map(s => s.trim()).filter(Boolean);
      const body = document.getElementById("new-body").value.trim() || "## Contexto\\nEscreva em Markdown usando [[wikilinks]]...";
      const lines = [
        "---",
        "id: " + kb + "/" + slugifyClient(title),
        "title: " + title,
        "type: " + type,
        "status: draft",
        "version: 1"
      ];
      if (project && (type === "app_context" || type === "learning")) lines.push("project: " + project);
      if (tags.length) lines.push("tags: [" + tags.join(", ") + "]");
      lines.push("---", "", "# " + title, "", body);
      pre.textContent = lines.join("\\n");
    }

    function autoFillKbSlug() {
      document.getElementById("new-kb-slug").value = slugifyClient(document.getElementById("new-kb-name").value);
    }

    async function createKnowledgeBase() {
      const fb = document.getElementById("create-kb-feedback");
      const name = document.getElementById("new-kb-name").value.trim();
      const slug = document.getElementById("new-kb-slug").value.trim().toLowerCase();
      const kind = document.getElementById("new-kb-kind").value;
      const description = document.getElementById("new-kb-desc").value.trim();
      if (!name || !slug) {
        fb.innerHTML = `<div class="alert err">Informe o nome e o slug da Base de Conhecimento.</div>`;
        return;
      }
      const res = await fetch("/api/kbs", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ slug, name, kind, description, readOnly: false })
      });
      const data = await res.json();
      if (!res.ok) {
        fb.innerHTML = `<div class="alert err">${escapeHtml(data.error || "Erro ao criar Base de Conhecimento")}</div>`;
        return;
      }
      fb.innerHTML = `<div class="alert ok">✓ Base de Conhecimento <code>kb://${escapeHtml(slug)}</code> criada!</div>`;
      document.getElementById("new-kb-name").value = "";
      document.getElementById("new-kb-slug").value = "";
      document.getElementById("new-kb-desc").value = "";
      showToast("Base kb://" + slug + " criada com sucesso");
      await loadKbs();
      updateCreatePreview();
    }

    function prefillFaqFromGap(query) {
      openCreateElement("faq");
      document.getElementById("new-title").value = query;
      document.getElementById("new-body").focus();
      updateCreatePreview();
    }

    async function runSearch() {
      const q = document.getElementById("search-q").value;
      const params = new URLSearchParams({ q, kb: selectedKb, project: selectedProject, type: selectedType, detail: "full" });
      const res = await fetch("/api/search?" + params.toString());
      const data = await res.json();
      const countEl = document.getElementById("results-count");
      if (countEl) countEl.textContent = data.results.length + " item(ns)";
      const container = document.getElementById("results");
      if (!data.results.length) {
        container.innerHTML = `
          <div class="empty-state alexandria-blueprint-grid">
            <h3>Nenhum conhecimento encontrado</h3>
            <p>A busca <code>${escapeHtml(q || "*")}</code> foi registrada em <strong>Telemetria &amp; Saúde</strong> como lacuna de conhecimento.</p>
            ${q ? `<button class="btn-primary" onclick="prefillFaqFromGap('${escapeHtml(q).replace(/'/g, "\\'")}')">Criar FAQ a partir desta dúvida</button>` : ""}
          </div>`;
        return;
      }
      window.__docsById = {};
      data.results.forEach(doc => { window.__docsById[doc.id] = doc; });
      container.innerHTML = data.results.map(doc => `
        <article class="doc-card">
          <div class="doc-zone-head">
            <div class="doc-top-meta">
              <span class="eyebrow mono">kb://${escapeHtml(doc.kb)}${doc.project ? " · project:" + escapeHtml(doc.project) : ""}</span>
              <span class="pill ${doc.status}">${statusLabel(doc.status)}</span>
            </div>
            <h3 class="doc-title">${escapeHtml(doc.title)}</h3>
            <div class="meta">
              <span class="pill kind-${doc.type}">[${doc.type}]</span>
              ${(doc.tags || []).map(t => `<span class="pill mono">#${escapeHtml(t)}</span>`).join("")}
              ${(doc.wikilinks || []).map(l => `<span class="wikilink-chip" onclick="searchByWikilink('${escapeHtml(l).replace(/'/g, "\\'")}')">[[${escapeHtml(l)}]]</span>`).join("")}
            </div>
          </div>

          <div class="doc-zone-body">
            <div class="doc-body">${escapeHtml(doc.body || doc.summary || "")}</div>
          </div>

          <div class="doc-zone-footer">
            <div class="row">
              <button class="btn-ghost" onclick="sendFeedback('${doc.id}', 'helpful')">✓ Útil (${(doc.feedback && doc.feedback.helpful) || 0})</button>
              <button class="btn-ghost" onclick="sendFeedback('${doc.id}', 'outdated')">▲ Desatualizado (${(doc.feedback && doc.feedback.outdated) || 0})</button>
              <button class="btn-ghost" onclick="sendFeedback('${doc.id}', 'failed')">✕ Falhou (${(doc.feedback && doc.feedback.failed) || 0})</button>
              ${(doc.backlinks && doc.backlinks.length) ? `<span style="font-size:11.5px;color:var(--shell-muted);margin-left:4px;">Backlinks: ${doc.backlinks.map(b => `<span class="wikilink-chip" onclick="searchByWikilink('${escapeHtml(b.title).replace(/'/g, "\\'")}')">[[${escapeHtml(b.title)}]]</span>`).join(" ")}</span>` : ""}
            </div>
            <div class="row">
              <button class="btn-ghost" onclick="openEditModalById('${escapeHtml(doc.id).replace(/'/g, "\\'")}')">Editar</button>
              <button class="btn-ghost" onclick="setStatus('${doc.id}', 'validated')">Validar</button>
              <button class="btn-ghost" onclick="setStatus('${doc.id}', 'canonical')">Canônico</button>
              ${doc.type !== 'playbook' ? `<button class="btn-ghost" onclick="promoteToPlaybook('${doc.id}', '${escapeHtml(doc.title).replace(/'/g, "\\'")}')">→ Playbook</button>` : ""}
              <button class="btn-ghost" onclick="setStatus('${doc.id}', 'deprecated')">Depreciar</button>
            </div>
          </div>
        </article>
      `).join("");
    }

    async function sendFeedback(id, outcome) {
      await fetch("/api/documents/feedback", { method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({ id, outcome }) });
      showToast("Feedback registrado (" + outcome + ")");
      runSearch();
    }

    async function promoteToPlaybook(sourceId, sourceTitle) {
      const title = prompt("Título do novo Playbook consolidado:", "Playbook — " + sourceTitle);
      if (!title) return;
      await fetch("/api/documents/promote", { method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({ sourceIds: [sourceId], title }) });
      showToast("Rascunho de Playbook enviado para a Inbox");
      await loadInbox();
      runSearch();
    }

    async function setStatus(id, status) {
      let reason = undefined;
      let supersededBy = undefined;
      if (status === "deprecated") {
        reason = prompt("Motivo da depreciação (opcional):", "Substituído por versão mais recente") || undefined;
        supersededBy = prompt("ID do documento substituto (opcional):", "") || undefined;
      }
      await fetch("/api/documents/status", { method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({ id, status, reason, supersededBy }) });
      showToast("Status atualizado para " + status);
      runSearch();
    }

    function renderDiffHtml(diffText) {
      return escapeHtml(diffText || "(sem alterações)").split("\\n").map(line => {
        if (line.startsWith("+") && !line.startsWith("+++")) return `<div style="color:#34d399;">${line}</div>`;
        if (line.startsWith("-") && !line.startsWith("---")) return `<div style="color:#f87171;">${line}</div>`;
        if (line.startsWith("@@")) return `<div style="color:#71d1f6;">${line}</div>`;
        return `<div>${line}</div>`;
      }).join("");
    }

    async function resolveProposal(id, decision) {
      await fetch("/api/proposals/resolve", { method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({ id, decision }) });
      showToast(decision === "approved" ? "Proposta aplicada como nova versão" : "Proposta rejeitada");
      await loadInbox();
      runSearch();
    }

    async function loadInbox() {
      const [draftRes, propRes] = await Promise.all([fetch("/api/drafts"), fetch("/api/proposals")]);
      const drafts = (await draftRes.json()).drafts || [];
      const proposals = (await propRes.json()).proposals || [];
      document.getElementById("draft-badge").textContent = drafts.length + proposals.length;

      document.getElementById("proposals-list").innerHTML = proposals.length
        ? `<h3 style="margin-bottom:10px;">Propostas de Atualização (${proposals.length})</h3>` + proposals.map(p => `
            <article class="doc-card" style="border-color:var(--shell-primary);">
              <div class="doc-zone-head">
                <div class="doc-top-meta">
                  <span class="eyebrow mono">${escapeHtml(p.docId)} · ${escapeHtml(p.id)}</span>
                  <span class="pill validated">proposta diff</span>
                </div>
                <h3 class="doc-title">${escapeHtml(p.proposedTitle)}</h3>
                ${p.reason ? `<p style="font-size:12.5px;color:var(--shell-muted);">${escapeHtml(p.reason)}</p>` : ""}
              </div>
              <div class="doc-zone-body"><pre class="code">${renderDiffHtml(p.diff)}</pre></div>
              <div class="doc-zone-footer">
                <span class="eyebrow">Aprovar incrementa a versão do Playbook</span>
                <div class="row">
                  <button class="btn-primary" onclick="resolveProposal('${p.id}', 'approved')">Aprovar &amp; Aplicar</button>
                  <button class="btn-ghost" onclick="resolveProposal('${p.id}', 'rejected')">Rejeitar</button>
                </div>
              </div>
            </article>
          `).join("")
        : "";

      const container = document.getElementById("inbox-list");
      if (!drafts.length && !proposals.length) {
        container.innerHTML = `<div class="empty-state alexandria-blueprint-grid"><h3>✓ Inbox zerada</h3><p>Nenhuma proposta ou rascunho pendente de curadoria.</p></div>`;
        return;
      }
      container.innerHTML = drafts.length
        ? `<h3 style="margin-bottom:10px;">Rascunhos Capturados (${drafts.length})</h3>` + drafts.map(doc => `
            <article class="doc-card">
              <div class="doc-zone-head">
                <div class="doc-top-meta">
                  <span class="eyebrow mono">kb://${escapeHtml(doc.kb)} · ${escapeHtml(doc.id)}</span>
                  <span class="pill draft">○ draft</span>
                </div>
                <h3 class="doc-title">${escapeHtml(doc.title)}</h3>
                <div class="meta"><span class="pill kind-${doc.type}">[${doc.type}]</span></div>
              </div>
              <div class="doc-zone-body"><div class="doc-body">${escapeHtml(doc.body || "")}</div></div>
              <div class="doc-zone-footer">
                <span class="eyebrow">Curadoria</span>
                <div class="row">
                  <button class="btn-primary" onclick="setStatus('${doc.id}', 'validated').then(loadInbox)">Validar</button>
                  <button class="btn-ghost" onclick="setStatus('${doc.id}', 'canonical').then(loadInbox)">Canônico</button>
                  <button class="btn-ghost" onclick="setStatus('${doc.id}', 'deprecated').then(loadInbox)">Descartar</button>
                </div>
              </div>
            </article>
          `).join("")
        : "";
    }

    async function createDoc(force = false) {
      const fb = document.getElementById("create-feedback");
      const forceBtn = document.getElementById("force-save-btn");
      const docType = document.getElementById("new-type").value;
      const questionsRaw = document.getElementById("new-questions").value.split("\\n").map(s => s.trim()).filter(Boolean);
      const payload = {
        kb: document.getElementById("new-kb").value,
        type: docType,
        subtype: docType === "learning" ? document.getElementById("new-subtype").value : undefined,
        project: (docType === "app_context" || docType === "learning") ? (document.getElementById("new-project").value.trim() || undefined) : undefined,
        questions: docType === "faq" ? questionsRaw : undefined,
        title: document.getElementById("new-title").value.trim(),
        body: document.getElementById("new-body").value.trim(),
        tags: document.getElementById("new-tags").value.split(",").map(s => s.trim()).filter(Boolean),
        force
      };
      const res = await fetch("/api/documents", { method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(payload) });
      const data = await res.json();
      if (res.status === 409 && data.duplicateDetected) {
        forceBtn.classList.remove("hidden");
        const candList = (data.candidates || []).map(c => `<li><code>${escapeHtml(c.id)}</code> — ${escapeHtml(c.title)} (${Math.round(c.similarity * 100)}%)</li>`).join("");
        fb.innerHTML = `<div class="alert err"><strong>Possível duplicata:</strong> ${escapeHtml(data.error)}<ul style="margin:6px 0 0 18px;">${candList}</ul></div>`;
        return;
      }
      forceBtn.classList.add("hidden");
      if (!res.ok) {
        fb.innerHTML = `<div class="alert err">${escapeHtml(data.error || "Erro ao salvar")}</div>`;
        return;
      }
      fb.innerHTML = `<div class="alert ok">Registrado em <code>${escapeHtml(data.document.id)}</code> como <strong>○ draft</strong>.</div>`;
      document.getElementById("new-title").value = "";
      document.getElementById("new-body").value = "";
      showToast("Salvo na Inbox como draft");
      updateCreatePreview();
      loadInbox();
      runSearch();
    }

    async function syncAll() {
      await fetch("/api/sync", { method: "POST" });
      showToast("Knowledge Bases sincronizadas");
      runSearch();
    }

    function toggleObsInboxField() {
      document.getElementById("obs-inbox-wrap").classList.toggle("hidden", document.getElementById("obs-mode").value !== "readwrite");
    }
    function slugifyClient(text) {
      return String(text).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "") || "obsidian-vault";
    }
    function pickDiscoveredVault(name, vaultPath) {
      document.getElementById("obs-path").value = vaultPath;
      document.getElementById("obs-name").value = name;
      document.getElementById("obs-slug").value = "obsidian-" + slugifyClient(name);
      inspectObsidianVault();
    }

    async function loadObsidian() {
      const res = await fetch("/api/obsidian/discover");
      const data = await res.json();
      const discovered = data.discoveredVaults || [];
      const connected = data.connectedVaults || [];
      document.getElementById("obs-discovered").innerHTML = discovered.length
        ? discovered.map(v => `
            <div class="gap-row">
              <div>
                <strong>${escapeHtml(v.name)}</strong> ${v.isOpen ? '<span class="pill canonical">aberto</span>' : ''}
                <div class="mono" style="font-size:11px;color:var(--shell-muted);word-break:break-all;">${escapeHtml(v.path)}</div>
              </div>
              <button class="btn-primary" onclick='pickDiscoveredVault(${JSON.stringify(v.name)}, ${JSON.stringify(v.path)})'>Selecionar</button>
            </div>
          `).join("")
        : `<p style="color:var(--shell-muted);font-size:12.5px;">Nenhum vault encontrado em <code>obsidian.json</code>. Informe o caminho ao lado.</p>`;

      document.getElementById("obs-connected").innerHTML = connected.length
        ? connected.map(kb => `
            <div class="gap-row" style="align-items:flex-start;">
              <div>
                <span class="eyebrow mono">kb://${escapeHtml(kb.slug)}</span>
                <strong style="display:block;">${escapeHtml(kb.name)}</strong>
                <div class="mono" style="font-size:11px;color:var(--shell-muted);word-break:break-all;">${escapeHtml(kb.path)}</div>
                <div class="meta" style="margin-top:6px;">
                  <span class="pill canonical">${kb.indexedCount || 0} notas</span>
                  <span class="pill">${kb.readOnly ? "Somente Leitura" : "Leitura + Escrita"}</span>
                </div>
              </div>
              <div class="row">
                <button class="btn-ghost" onclick="syncObsidianKb('${kb.slug}')">Sync</button>
                <button class="btn-ghost" onclick="selectKb('${kb.slug}')">Abrir</button>
                <button class="btn-ghost" onclick="disconnectObsidianKb('${kb.slug}')">Desconectar</button>
              </div>
            </div>
          `).join("")
        : `<p style="color:var(--shell-muted);font-size:12.5px;">Nenhum Vault do Obsidian conectado ainda.</p>`;
    }

    async function inspectObsidianVault() {
      const out = document.getElementById("obs-inspect-result");
      const vaultPath = document.getElementById("obs-path").value.trim();
      const ignoreFolders = document.getElementById("obs-ignore").value.split(",").map(s => s.trim()).filter(Boolean);
      const res = await fetch("/api/obsidian/inspect", { method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({ path: vaultPath, ignoreFolders }) });
      const data = await res.json();
      if (!res.ok || !data.valid) {
        out.innerHTML = `<div class="alert err">${escapeHtml(data.error || "Pasta inválida")}</div>`;
        return;
      }
      if (!document.getElementById("obs-name").value.trim()) document.getElementById("obs-name").value = data.name;
      if (!document.getElementById("obs-slug").value.trim()) document.getElementById("obs-slug").value = "obsidian-" + slugifyClient(data.name);
      out.innerHTML = `<div class="alert ok">✓ Pasta válida: <strong>${data.markdownCount}</strong> notas <code>.md</code> ${data.hasObsidianDir ? "· <code>.obsidian/</code> detectado" : ""}</div>`;
    }

    async function saveObsidianVault() {
      const fb = document.getElementById("obs-save-feedback");
      const vaultPath = document.getElementById("obs-path").value.trim();
      const name = document.getElementById("obs-name").value.trim();
      const slug = document.getElementById("obs-slug").value.trim().toLowerCase();
      const readOnly = document.getElementById("obs-mode").value !== "readwrite";
      const inboxFolder = readOnly ? "" : document.getElementById("obs-inbox").value.trim();
      const ignoreFolders = document.getElementById("obs-ignore").value.split(",").map(s => s.trim()).filter(Boolean);
      if (!vaultPath || !name || !slug) {
        fb.innerHTML = `<div class="alert err">Preencha caminho, nome e slug do Vault.</div>`;
        return;
      }
      const res = await fetch("/api/kbs", { method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({ slug, name, path: vaultPath, kind: "obsidian", readOnly, inboxFolder, ignoreFolders }) });
      const data = await res.json();
      if (!res.ok) { fb.innerHTML = `<div class="alert err">${escapeHtml(data.error || "Erro")}</div>`; return; }
      fb.innerHTML = `<div class="alert ok">✓ Obsidian sincronizado: <strong>${data.sync.indexed}</strong> notas em <code>kb://${escapeHtml(slug)}</code>.</div>`;
      showToast("Vault Obsidian conectado!");
      await loadKbs();
      await loadObsidian();
    }

    async function syncObsidianKb(slug) {
      await fetch("/api/sync", { method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({ kb: slug }) });
      showToast("Vault sincronizado");
      loadObsidian();
    }
    async function disconnectObsidianKb(slug) {
      if (!confirm("Desconectar este Vault? Nenhum arquivo do Obsidian será apagado.")) return;
      await fetch("/api/obsidian/disconnect", { method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({ slug }) });
      if (selectedKb === slug) selectedKb = "";
      showToast("Vault desconectado (arquivos preservados)");
      await loadKbs();
      await loadObsidian();
    }

    let editingDocId = null;
    function openEditModalById(id) {
      const doc = (window.__docsById || {})[id];
      if (!doc) return;
      editingDocId = doc.id;
      document.getElementById("edit-doc-id").textContent = doc.id;
      document.getElementById("edit-title").value = doc.title;
      document.getElementById("edit-tags").value = (doc.tags || []).join(", ");
      document.getElementById("edit-body").value = doc.body || "";
      document.getElementById("edit-feedback").innerHTML = "";
      document.getElementById("edit-modal").classList.remove("hidden");
    }
    function closeEditModal() {
      editingDocId = null;
      document.getElementById("edit-modal").classList.add("hidden");
    }
    async function saveEdit() {
      if (!editingDocId) return;
      const fb = document.getElementById("edit-feedback");
      const res = await fetch("/api/documents/update", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
          id: editingDocId,
          title: document.getElementById("edit-title").value.trim(),
          tags: document.getElementById("edit-tags").value.split(",").map(s => s.trim()).filter(Boolean),
          body: document.getElementById("edit-body").value
        })
      });
      const data = await res.json();
      if (!res.ok) { fb.innerHTML = `<div class="alert err">${escapeHtml(data.error)}</div>`; return; }
      closeEditModal();
      showToast("Nova versão salva");
      runSearch();
    }

    async function loadTokens() {
      const res = await fetch("/api/tokens");
      const tokens = (await res.json()).tokens || [];
      document.getElementById("tok-list").innerHTML = tokens.length
        ? tokens.map(t => `
            <div class="gap-row">
              <div>
                <strong>${escapeHtml(t.name)}</strong> <code class="pill">${escapeHtml(t.prefix)}</code>
                <div style="font-size:11.5px;color:var(--shell-muted);">KBs: <code>${escapeHtml(t.allowedKbs.join(", "))}</code> · ${escapeHtml(t.permissions.join(", "))}</div>
              </div>
              <button class="btn-ghost" onclick="revokeToken('${t.id}')">Revogar</button>
            </div>
          `).join("")
        : `<p style="color:var(--shell-muted);font-size:12.5px;">Nenhum token criado ainda.</p>`;
    }
    async function createToken() {
      const name = document.getElementById("tok-name").value.trim();
      const allowedKbs = document.getElementById("tok-kbs").value.split(",").map(s => s.trim()).filter(Boolean);
      const permissions = document.getElementById("tok-perms").value.split(",");
      const res = await fetch("/api/tokens", { method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({ name, allowedKbs, permissions }) });
      const data = await res.json();
      if (!res.ok) { document.getElementById("tok-created").innerHTML = `<div class="alert err">${escapeHtml(data.error)}</div>`; return; }
      document.getElementById("tok-created").innerHTML = `<div class="alert ok">Token gerado: <code style="user-select:all;">${escapeHtml(data.token)}</code></div>`;
      document.getElementById("mcp-bearer").value = data.token;
      document.getElementById("tok-name").value = "";
      showToast("Token Bearer criado!");
      loadTokens();
    }
    function copyMcpConfigSnippet() {
      const tok = document.getElementById("mcp-bearer").value.trim() || "alx_SEU_TOKEN_AQUI";
      const snippet = JSON.stringify({
        mcpServers: {
          alexandria: {
            url: window.location.origin + "/mcp",
            headers: { Authorization: "Bearer " + tok }
          }
        }
      }, null, 2);
      navigator.clipboard?.writeText(snippet);
      showToast("mcp_config.json copiado!");
    }
    async function revokeToken(id) {
      await fetch("/api/tokens/revoke", { method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({ id }) });
      showToast("Token revogado");
      loadTokens();
    }

    async function callMcpPreset(method, params) {
      const out = document.getElementById("mcp-output");
      out.textContent = "Executando...";
      const headers = {"Content-Type": "application/json"};
      const bearer = document.getElementById("mcp-bearer").value.trim();
      if (bearer) headers["Authorization"] = "Bearer " + bearer;
      const res = await fetch("/mcp", { method: "POST", headers, body: JSON.stringify({ jsonrpc: "2.0", id: Date.now(), method, params }) });
      out.textContent = JSON.stringify(await res.json(), null, 2);
    }

    async function loadDoctor() {
      const [docRes, anaRes] = await Promise.all([fetch("/api/doctor"), fetch("/api/analytics")]);
      const d = await docRes.json();
      const a = await anaRes.json();
      const topHitsHtml = (a.topHits || []).length
        ? a.topHits.map(h => `<div class="gap-row"><div><strong>${escapeHtml(h.title)}</strong> <span class="pill kind-${h.type}">[${h.type}]</span></div><strong class="mono" style="color:var(--shell-accent);">${h.hits} hits</strong></div>`).join("")
        : `<p style="color:var(--shell-muted);font-size:12.5px;">Ainda sem acessos MCP registrados.</p>`;
      const reviewHtml = (d.needsReview || []).length
        ? d.needsReview.map(item => `<div class="gap-row"><div><strong>${escapeHtml(item.title)}</strong><div style="font-size:11.5px;color:var(--shell-muted);">✓ ${item.helpful} · ▲ ${item.outdated} · ✕ ${item.failed}</div></div><button class="btn-ghost" onclick="setStatus('${item.id}', 'deprecated').then(loadDoctor)">Depreciar</button></div>`).join("")
        : `<p style="color:var(--shell-muted);font-size:12.5px;">Nenhum item sinalizado para revisão.</p>`;
      const gapsHtml = (d.recentZeroResultQueries || []).length
        ? d.recentZeroResultQueries.map(q => `<div class="gap-row"><div><strong class="mono">${escapeHtml(q.query)}</strong><div style="font-size:11px;color:var(--shell-muted);">${escapeHtml(q.createdAt)}</div></div><button class="btn-ghost" onclick="prefillFaqFromGap('${escapeHtml(q.query).replace(/'/g, "\\'")}')">Criar FAQ</button></div>`).join("")
        : `<p style="color:var(--shell-muted);font-size:12.5px;">Nenhuma lacuna registrada.</p>`;
      const brokenHtml = (d.brokenWikilinks || []).length
        ? d.brokenWikilinks.map(b => `<div class="gap-row"><div><strong class="mono">[[${escapeHtml(b.target)}]]</strong><div style="font-size:11px;color:var(--shell-muted);">em ${escapeHtml(b.source)}</div></div></div>`).join("")
        : `<p style="color:var(--shell-muted);font-size:12.5px;">Nenhum wikilink quebrado detectado.</p>`;

      document.getElementById("doctor-content").innerHTML = `
        <div class="stat-grid">
          <div class="stat"><strong style="color:${d.healthy ? 'var(--alex-status-canonical)' : 'var(--alex-status-blocked)'};">${d.healthy ? "✓ Saudável" : "✕ Atenção"}</strong><span>Workspace</span></div>
          <div class="stat"><strong>${d.totalDocuments}</strong><span>Documentos (${d.totalKnowledgeBases} KBs)</span></div>
          <div class="stat"><strong style="color:var(--shell-accent);">${a.queries.resolutionRatePct}%</strong><span>Resolução (${a.queries.total} buscas)</span></div>
          <div class="stat"><strong style="color:var(--alex-status-draft);">${d.draftDocuments}</strong><span>Drafts na Inbox</span></div>
        </div>
        <div class="grid-2col">
          <div class="panel"><span class="eyebrow">Consumo MCP</span><div class="panel-title">Top Hits</div>${topHitsHtml}</div>
          <div class="panel"><span class="eyebrow">Anti-Entropia</span><div class="panel-title">Itens Sinalizados</div>${reviewHtml}</div>
          <div class="panel"><span class="eyebrow">Descoberta de Dúvidas</span><div class="panel-title">Lacunas (Zero-Result)</div>${gapsHtml}</div>
          <div class="panel"><span class="eyebrow">Grafo Obsidian</span><div class="panel-title">Wikilinks Quebrados</div>${brokenHtml}</div>
        </div>
      `;
    }

    function escapeHtml(str) {
      return String(str).replace(/[&<>"']/g, m => ({ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }[m]));
    }

    Promise.all([loadKbs(), loadProjects()]).then(() => { runSearch(); loadInbox(); updateCreatePreview(); });
  </script>
</body>
</html>
"""
