from __future__ import annotations

UI_HTML = """<!DOCTYPE html>
<html lang="pt-BR" data-theme="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Alexandria by AuronForge — Conhecimento preservado. Luz para cada decisão.</title>
  <link rel="icon" type="image/svg+xml" href="/brand/favicon.svg" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/brand/tokens.css" />
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: var(--alex-font-sans);
      background: var(--alex-bg);
      color: var(--alex-text);
      line-height: 1.6;
      -webkit-font-smoothing: antialiased;
      transition: background 0.2s ease, color 0.2s ease;
    }
    code, pre, .mono { font-family: var(--alex-font-mono); }

    /* Header */
    header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      padding: 12px 24px;
      border-bottom: 1px solid var(--alex-border);
      background: var(--alex-surface);
      position: sticky;
      top: 0;
      z-index: 20;
      box-shadow: var(--alex-shadow-sm);
    }
    .brand { display: flex; align-items: center; gap: 14px; }
    .brand-logo { height: 42px; width: auto; display: block; }
    [data-theme="light"] .logo-dark { display: none; }
    [data-theme="dark"] .logo-light { display: none; }
    .mcp-pill {
      font-family: var(--alex-font-mono);
      font-size: 0.72rem;
      font-weight: 500;
      padding: 4px 10px;
      border-radius: var(--alex-radius-pill);
      background: var(--alex-mcp-active-soft);
      color: var(--alex-accent);
      border: 1px solid rgba(0, 166, 226, 0.28);
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }
    .mcp-dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: var(--alex-mcp-active);
      box-shadow: 0 0 8px var(--alex-mcp-active);
    }

    .header-right { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
    .tabs { display: flex; gap: 4px; background: var(--alex-surface-elevated); padding: 4px; border-radius: var(--alex-radius-md); border: 1px solid var(--alex-border); }
    .tab-btn {
      background: transparent;
      color: var(--alex-text-secondary);
      border: none;
      padding: 7px 13px;
      border-radius: 7px;
      cursor: pointer;
      font-family: var(--alex-font-sans);
      font-weight: 500;
      font-size: 0.85rem;
      transition: all 0.15s ease;
    }
    .tab-btn:hover { color: var(--alex-text); }
    .tab-btn.active {
      background: var(--alex-surface);
      color: var(--alex-text);
      font-weight: 600;
      box-shadow: var(--alex-shadow-sm);
    }
    .theme-toggle {
      background: var(--alex-surface-elevated);
      color: var(--alex-text);
      border: 1px solid var(--alex-border);
      padding: 7px 12px;
      border-radius: var(--alex-radius-sm);
      cursor: pointer;
      font-size: 0.82rem;
      font-weight: 500;
    }
    .theme-toggle:hover { border-color: var(--alex-accent); }

    /* Sub-banner tagline */
    .hero-strip {
      border-bottom: 1px solid var(--alex-border);
      background-color: var(--alex-surface);
      padding: 14px 24px;
    }
    .hero-inner {
      max-width: 1200px;
      margin: 0 auto;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      flex-wrap: wrap;
    }
    .tagline {
      margin: 0;
      font-size: 0.92rem;
      color: var(--alex-text-secondary);
    }
    .tagline strong { color: var(--alex-text); font-weight: 600; }
    .gold-dot { color: var(--alex-brand-highlight); font-weight: 700; margin: 0 6px; }

    /* Layout */
    main { max-width: 1200px; margin: 24px auto; padding: 0 20px 64px; }
    .panel {
      background: var(--alex-surface);
      border: 1px solid var(--alex-border);
      border-radius: var(--alex-radius-md);
      padding: 18px;
      margin-bottom: 16px;
      box-shadow: var(--alex-shadow-sm);
    }
    .grid-2 { display: grid; grid-template-columns: 276px 1fr; gap: 18px; align-items: start; }
    @media (max-width: 860px) { .grid-2 { grid-template-columns: 1fr; } }

    .eyebrow {
      font-size: 0.72rem;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: var(--alex-tracking-eyebrow);
      color: var(--alex-text-muted);
    }

    input, select, textarea {
      width: 100%;
      background: var(--alex-bg);
      color: var(--alex-text);
      border: 1px solid var(--alex-border);
      border-radius: var(--alex-radius-sm);
      padding: 9px 12px;
      font-family: var(--alex-font-sans);
      font-size: 0.9rem;
      outline: none;
      transition: border-color 0.15s ease;
    }
    input:focus, select:focus, textarea:focus { border-color: var(--alex-accent); }
    textarea { min-height: 140px; resize: vertical; font-family: var(--alex-font-mono); font-size: 0.85rem; }

    button.primary {
      background: var(--alex-accent);
      color: #ffffff;
      border: none;
      padding: 9px 16px;
      border-radius: var(--alex-radius-sm);
      font-weight: 600;
      font-size: 0.88rem;
      cursor: pointer;
    }
    [data-theme="dark"] button.primary { color: #082a3a; }
    button.primary:hover { background: var(--alex-accent-hover); }

    button.secondary {
      background: var(--alex-surface-elevated);
      color: var(--alex-text);
      border: 1px solid var(--alex-border);
      padding: 6px 11px;
      border-radius: var(--alex-radius-sm);
      cursor: pointer;
      font-size: 0.78rem;
      font-weight: 500;
    }
    button.secondary:hover { border-color: var(--alex-accent); color: var(--alex-accent); }

    /* Sidebar KBs */
    .kb-item {
      padding: 10px 12px;
      border-radius: var(--alex-radius-sm);
      cursor: pointer;
      border: 1px solid transparent;
      margin-bottom: 6px;
      transition: all 0.15s ease;
    }
    .kb-item:hover { background: var(--alex-surface-elevated); }
    .kb-item.active {
      background: var(--alex-accent-soft);
      border-color: rgba(0, 166, 226, 0.35);
    }
    .kb-item strong { display: block; font-size: 0.9rem; }
    .kb-item small {
      color: var(--alex-text-muted);
      display: block;
      font-size: 0.75rem;
      font-family: var(--alex-font-mono);
      margin-top: 2px;
    }

    /* Document Cards */
    .doc-card {
      background: var(--alex-surface);
      border: 1px solid var(--alex-border);
      border-radius: var(--alex-radius-md);
      padding: 16px 18px;
      margin-bottom: 12px;
      box-shadow: var(--alex-shadow-sm);
    }
    .doc-header { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; flex-wrap: wrap; }
    .doc-title {
      margin: 4px 0 8px;
      font-size: 1.05rem;
      font-weight: 600;
      letter-spacing: var(--alex-tracking-heading);
    }
    .meta { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; align-items: center; }

    /* Semantic Pills — Lifecycle */
    .pill {
      font-size: 0.72rem;
      font-weight: 600;
      padding: 2px 8px;
      border-radius: var(--alex-radius-pill);
      background: var(--alex-surface-elevated);
      color: var(--alex-text-secondary);
      border: 1px solid transparent;
    }
    .pill.canonical { background: var(--alex-status-canonical-soft); color: var(--alex-status-canonical); }
    .pill.validated { background: var(--alex-status-validated-soft); color: var(--alex-status-validated); }
    .pill.draft { background: var(--alex-status-draft-soft); color: var(--alex-status-draft); }
    .pill.deprecated { background: var(--alex-status-deprecated-soft); color: var(--alex-status-deprecated); }

    /* Semantic Pills — 4 Knowledge Kinds */
    .pill.kind-playbook { background: var(--alex-kind-playbook-soft); color: var(--alex-kind-playbook); font-family: var(--alex-font-mono); }
    .pill.kind-learning { background: var(--alex-kind-learning-soft); color: var(--alex-kind-learning); font-family: var(--alex-font-mono); }
    .pill.kind-reference { background: var(--alex-kind-reference-soft); color: var(--alex-kind-reference); font-family: var(--alex-font-mono); }
    .pill.kind-faq { background: var(--alex-kind-faq-soft); color: var(--alex-kind-faq); font-family: var(--alex-font-mono); }

    /* Wikilink chip */
    .wikilink-chip {
      font-family: var(--alex-font-mono);
      font-size: 0.73rem;
      padding: 2px 8px;
      border-radius: var(--alex-radius-sm);
      background: var(--alex-wikilink-bg);
      color: var(--alex-wikilink);
      cursor: pointer;
    }
    .wikilink-chip:hover { text-decoration: underline; }

    .doc-body {
      white-space: pre-wrap;
      font-size: 0.92rem;
      line-height: 1.7;
      max-width: var(--alex-measure-editorial);
      color: var(--alex-text-secondary);
      background: var(--alex-bg);
      border: 1px solid var(--alex-border);
      padding: 14px 16px;
      border-radius: var(--alex-radius-sm);
      margin: 8px 0 4px;
    }

    .empty-state {
      text-align: center;
      padding: 40px 24px;
      border: 1px dashed var(--alex-border-strong);
      border-radius: var(--alex-radius-md);
      background-color: var(--alex-surface);
    }
    .empty-state h3 { margin: 0 0 6px; letter-spacing: var(--alex-tracking-heading); }
    .empty-state p { margin: 0 0 14px; color: var(--alex-text-muted); font-size: 0.9rem; }

    .row { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
    .form-group { margin-bottom: 14px; }
    .form-group label { display: block; font-size: 0.8rem; font-weight: 600; color: var(--alex-text-secondary); margin-bottom: 5px; }

    .alert { padding: 11px 14px; border-radius: var(--alex-radius-sm); margin-top: 12px; font-size: 0.88rem; }
    .alert.ok { background: var(--alex-status-canonical-soft); border: 1px solid var(--alex-status-canonical); color: var(--alex-status-canonical); }
    .alert.err { background: var(--alex-status-blocked-soft); border: 1px solid var(--alex-status-blocked); color: var(--alex-status-blocked); }
    .hidden { display: none !important; }
    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(16, 20, 25, 0.68);
      z-index: 50;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }

    pre.code {
      background: var(--alex-neutral-950);
      border: 1px solid var(--alex-neutral-700);
      border-radius: var(--alex-radius-sm);
      padding: 14px;
      overflow-x: auto;
      font-size: 0.82rem;
      color: var(--alex-cyan-200);
    }

    .stat-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin-bottom: 18px; }
    .stat {
      background: var(--alex-bg);
      border: 1px solid var(--alex-border);
      border-radius: var(--alex-radius-md);
      padding: 14px 16px;
    }
    .stat strong { display: block; font-size: 1.55rem; font-family: var(--alex-font-mono); letter-spacing: var(--alex-tracking-heading); }
    .stat span { color: var(--alex-text-muted); font-size: 0.78rem; }

    .gap-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      padding: 10px 12px;
      border: 1px solid var(--alex-border);
      border-radius: var(--alex-radius-sm);
      background: var(--alex-bg);
      margin-bottom: 8px;
    }

    footer {
      text-align: center;
      padding: 20px;
      border-top: 1px solid var(--alex-border);
      color: var(--alex-text-muted);
      font-size: 0.8rem;
    }
    footer strong { color: var(--alex-text); }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <img class="brand-logo logo-light" src="/brand/logo-light.svg" alt="Alexandria by AuronForge" />
      <img class="brand-logo logo-dark" src="/brand/logo-dark.svg" alt="Alexandria by AuronForge" />
      <span class="mcp-pill"><span class="mcp-dot"></span>MCP-First • Local</span>
    </div>

    <div class="header-right">
      <nav class="tabs">
        <button class="tab-btn active" onclick="showTab('explore', this)">Explorar</button>
        <button class="tab-btn" onclick="showTab('inbox', this)">Inbox <span id="draft-badge" class="pill draft" style="margin-left:4px;">0</span></button>
        <button class="tab-btn" onclick="showTab('obsidian', this)">Obsidian</button>
        <button class="tab-btn" onclick="showTab('create', this)">+ Novo Registro</button>
        <button class="tab-btn" onclick="showTab('mcp', this)">MCP &amp; Tokens</button>
        <button class="tab-btn" onclick="showTab('doctor', this)">Telemetria &amp; Saúde</button>
      </nav>
      <button id="theme-btn" class="theme-toggle" onclick="toggleTheme()">Modo Escuro</button>
    </div>
  </header>

  <div class="hero-strip alexandria-blueprint-grid">
    <div class="hero-inner">
      <p class="tagline">
        <strong>Conhecimento preservado. Luz para cada decisão.</strong>
        <span class="gold-dot">·</span>
        Playbooks, Memória de Aprendizados, Obsidian &amp; FAQs via MCP
      </p>
      <span class="eyebrow">AuronForge AI Hub</span>
    </div>
  </div>

  <main>
    <!-- TAB: EXPLORE -->
    <section id="tab-explore">
      <div class="grid-2">
        <aside class="panel">
          <div class="row" style="justify-content:space-between;margin-bottom:12px;">
            <span class="eyebrow">Knowledge Bases</span>
            <button class="secondary" onclick="syncAll()">Sincronizar</button>
          </div>
          <div id="kb-list"></div>
          <hr style="border:none;border-top:1px solid var(--alex-border);margin:14px 0;" />
          <details>
            <summary style="cursor:pointer;font-size:0.82rem;font-weight:600;color:var(--alex-accent);">+ Nova KB / Conectar Obsidian</summary>
            <div style="margin-top:10px;">
              <div class="form-group"><label>Slug (ex: meu-obsidian)</label><input id="kb-slug" placeholder="obsidian-pessoal" /></div>
              <div class="form-group"><label>Nome</label><input id="kb-name" placeholder="Obsidian Second Brain" /></div>
              <div class="form-group">
                <label>Tipo</label>
                <select id="kb-kind">
                  <option value="obsidian">obsidian (Vault externo)</option>
                  <option value="context">context (Base para IAs)</option>
                  <option value="playbooks">playbooks</option>
                  <option value="learnings">learnings</option>
                  <option value="faq">faq</option>
                </select>
              </div>
              <div class="form-group"><label>Caminho (opcional p/ KB interna; absoluto p/ Vault Obsidian)</label><input id="kb-path" placeholder="C:/Users/.../MeuVault" /></div>
              <button class="primary" style="width:100%;" onclick="registerKb()">Registrar &amp; Sincronizar</button>
              <div id="kb-feedback"></div>
            </div>
          </details>
        </aside>

        <div>
          <div class="panel">
            <div class="row">
              <input id="search-q" placeholder="Buscar em playbooks, aprendizados, contexto Obsidian ou dúvidas..." onkeydown="if(event.key==='Enter') runSearch()" style="flex:1;min-width:220px;" />
              <select id="search-type" style="width:185px;">
                <option value="">Todos os tipos</option>
                <option value="playbook">playbook</option>
                <option value="learning">learning</option>
                <option value="reference">reference (Obsidian/Contexto)</option>
                <option value="faq">faq (Dúvidas)</option>
              </select>
              <button class="primary" onclick="runSearch()">Buscar</button>
            </div>
          </div>
          <div id="results"></div>
        </div>
      </div>
    </section>

    <!-- TAB: INBOX DE CURADORIA -->
    <section id="tab-inbox" class="hidden">
      <div class="panel">
        <div class="row" style="justify-content:space-between;margin-bottom:14px;">
          <div>
            <span class="eyebrow">Ciclo Anti-Entropia • Revisão Humana</span>
            <h2 style="margin:4px 0 0;letter-spacing:var(--alex-tracking-heading);">Inbox de Curadoria (Propostas &amp; Drafts)</h2>
          </div>
          <button class="secondary" onclick="loadInbox()">Atualizar Inbox</button>
        </div>
        <div id="proposals-list" style="margin-bottom:18px;"></div>
        <div id="inbox-list"></div>
      </div>
    </section>

    <!-- TAB: OBSIDIAN SECOND BRAIN SETUP -->
    <section id="tab-obsidian" class="hidden">
      <div class="grid-2" style="grid-template-columns: 1fr 1.15fr;">
        <div>
          <div class="panel">
            <div class="row" style="justify-content:space-between;margin-bottom:10px;">
              <div>
                <span class="eyebrow">Auto-Descoberta Local</span>
                <h2 style="margin:4px 0 0;letter-spacing:var(--alex-tracking-heading);">Vaults Detectados no Obsidian</h2>
              </div>
              <button class="secondary" onclick="loadObsidian()">Redetectar</button>
            </div>
            <p style="color:var(--alex-text-secondary);font-size:0.86rem;margin-top:0;">
              A Alexandria lê a lista de vaults configurados no seu Obsidian local (somente leitura) para conectar seu Second Brain em 1 clique.
            </p>
            <div id="obs-discovered"></div>
          </div>

          <div class="panel">
            <span class="eyebrow">Vaults Ativos na Alexandria</span>
            <h2 style="margin:4px 0 12px;letter-spacing:var(--alex-tracking-heading);">Obsidian Conectados</h2>
            <div id="obs-connected"></div>
          </div>
        </div>

        <div class="panel">
          <span class="eyebrow">Configuração de Vault • Obsidian-Native</span>
          <h2 style="margin:4px 0 14px;letter-spacing:var(--alex-tracking-heading);">Conectar ou Configurar Vault do Obsidian</h2>
          <div class="form-group">
            <label>Caminho da pasta do Vault do Obsidian</label>
            <div class="row">
              <input id="obs-path" class="mono" placeholder="C:/Users/seu-usuario/Documents/MeuVault" style="flex:1;" />
              <button class="secondary" onclick="inspectObsidianVault()">Inspecionar Pasta</button>
            </div>
          </div>
          <div id="obs-inspect-result" style="margin-bottom:12px;"></div>

          <div class="row">
            <div class="form-group" style="flex:1;">
              <label>Nome do Vault na Alexandria</label>
              <input id="obs-name" placeholder="Ex.: Obsidian Pessoal" />
            </div>
            <div class="form-group" style="flex:1;">
              <label>Slug da KB (URI kb://...)</label>
              <input id="obs-slug" class="mono" placeholder="Ex.: obsidian-pessoal" />
            </div>
          </div>

          <div class="row">
            <div class="form-group" style="flex:1;">
              <label>Modo de Acesso ao Vault</label>
              <select id="obs-mode" onchange="toggleObsInboxField()">
                <option value="readonly">Somente Leitura (Seguro — nunca altera seu Vault)</option>
                <option value="readwrite">Leitura &amp; Escrita (Agentes podem salvar rascunhos no Vault)</option>
              </select>
            </div>
            <div id="obs-inbox-wrap" class="form-group hidden" style="flex:1;">
              <label>Subpasta Inbox p/ novos rascunhos</label>
              <input id="obs-inbox" class="mono" value="_alexandria-inbox" placeholder="_alexandria-inbox" />
            </div>
          </div>

          <div class="form-group">
            <label>Pastas ignoradas na sincronização (separadas por vírgula)</label>
            <input id="obs-ignore" class="mono" value=".obsidian, .trash, .git, templates" />
          </div>

          <button class="primary" onclick="saveObsidianVault()">Salvar &amp; Sincronizar Vault</button>
          <div id="obs-save-feedback"></div>
        </div>
      </div>
    </section>

    <!-- TAB: CREATE -->
    <section id="tab-create" class="hidden">
      <div class="panel" style="max-width:780px;">
        <span class="eyebrow">Captura Obsidian-Native • Secret Scanner Ativo</span>
        <h2 style="margin:6px 0 16px;letter-spacing:var(--alex-tracking-heading);">Registrar Conhecimento na Alexandria</h2>
        <div class="row">
          <div class="form-group" style="flex:1;">
            <label>Knowledge Base</label>
            <select id="new-kb"></select>
          </div>
          <div class="form-group" style="flex:1;">
            <label>Tipo de Conhecimento</label>
            <select id="new-type">
              <option value="learning">learning — Aprendizado / ADR / Bugfix</option>
              <option value="playbook">playbook — Procedimento / Checklist</option>
              <option value="faq">faq — Dúvida do Usuário (Q&amp;A)</option>
              <option value="reference">reference — Contexto / Second Brain</option>
            </select>
          </div>
        </div>
        <div class="form-group">
          <label>Título ou Pergunta Principal</label>
          <input id="new-title" placeholder="Ex.: Como evitar lock de SQLite no Windows" />
        </div>
        <div class="form-group">
          <label>Tags (separadas por vírgula)</label>
          <input id="new-tags" placeholder="sqlite, windows, python, mcp" />
        </div>
        <div class="form-group">
          <label>Conteúdo em Markdown (aceita [[wikilinks]] e #tags — credenciais são bloqueadas automaticamente)</label>
          <textarea id="new-body" placeholder="Descreva o contexto, passos ou solução. Você pode conectar notas usando [[Como Usar a Alexandria nos Projetos]]."></textarea>
        </div>
        <div class="row">
          <button class="primary" onclick="createDoc(false)">Salvar como Draft</button>
          <button id="force-save-btn" class="secondary hidden" onclick="createDoc(true)">Salvar mesmo assim (ignorar duplicata)</button>
        </div>
        <div id="create-feedback"></div>
      </div>
    </section>

    <!-- TAB: MCP & TOKENS (STREAMABLE HTTP) -->
    <section id="tab-mcp" class="hidden">
      <div class="grid-2" style="grid-template-columns: 1fr 1fr;">
        <div class="panel">
          <span class="eyebrow">Streamable HTTP • Escopo por Knowledge Base</span>
          <h2 style="margin:6px 0 8px;letter-spacing:var(--alex-tracking-heading);">Tokens de Acesso MCP</h2>
          <p style="color:var(--alex-text-secondary);margin-top:0;font-size:0.86rem;">
            Crie tokens Bearer restritos a KBs específicas (ex.: liberar apenas <code>playbooks,faqs</code> para um agente externo).
          </p>
          <div class="row" style="margin-bottom:10px;">
            <input id="tok-name" placeholder="Nome (ex: Agente Suporte)" style="flex:1;" />
            <input id="tok-kbs" placeholder="KBs (ex: playbooks,faqs ou *)" value="*" style="flex:1;" />
            <select id="tok-perms" style="width:150px;">
              <option value="read,write">Leitura + Escrita</option>
              <option value="read">Somente Leitura</option>
            </select>
            <button class="primary" onclick="createToken()">Gerar Token</button>
          </div>
          <div id="tok-created"></div>
          <div id="tok-list" style="margin-top:12px;"></div>
        </div>

        <div class="panel">
          <span class="eyebrow">Protocolo MCP Nativo • JSON-RPC 2.0</span>
          <h2 style="margin:6px 0 8px;letter-spacing:var(--alex-tracking-heading);">Playground MCP ao Vivo</h2>
          <div class="form-group">
            <label>Authorization Bearer Token (opcional — teste restrição por KB!)</label>
            <input id="mcp-bearer" class="mono" placeholder="alx_... (vazio = acesso local completo)" />
          </div>
          <div class="row" style="margin-bottom:12px;">
            <button class="secondary mono" onclick="callMcpPreset('tools/list', {})">tools/list</button>
            <button class="secondary mono" onclick="callMcpPreset('resources/list', {})">resources/list</button>
            <button class="secondary mono" onclick="callMcpPreset('tools/call', {name:'list_knowledge_bases', arguments:{}})">list_knowledge_bases</button>
            <button class="secondary mono" onclick="callMcpPreset('tools/call', {name:'get_project_briefing', arguments:{project:'alexandria-demo'}})">get_project_briefing</button>
            <button class="secondary mono" onclick="callMcpPreset('tools/call', {name:'answer_faq', arguments:{question:'como conectar obsidian'}})">answer_faq</button>
          </div>
          <pre id="mcp-output" class="code">Selecione uma chamada MCP acima para inspecionar o retorno JSON-RPC...</pre>
        </div>
      </div>
    </section>

    <!-- MODAL DE EDIÇÃO -->
    <div id="edit-modal" class="modal-backdrop hidden" onclick="if(event.target===this) closeEditModal()">
      <div class="panel" style="width:100%;max-width:740px;margin:0;box-shadow:var(--alex-shadow-md);">
        <div class="row" style="justify-content:space-between;margin-bottom:12px;">
          <div>
            <span class="eyebrow mono" id="edit-doc-id"></span>
            <h2 style="margin:2px 0 0;">Editar Documento (Markdown Obsidian-Native)</h2>
          </div>
          <button class="secondary" onclick="closeEditModal()">Fechar</button>
        </div>
        <div class="form-group"><label>Título</label><input id="edit-title" /></div>
        <div class="form-group"><label>Tags (separadas por vírgula)</label><input id="edit-tags" /></div>
        <div class="form-group"><label>Conteúdo Markdown</label><textarea id="edit-body" style="min-height:200px;"></textarea></div>
        <div class="row">
          <button class="primary" onclick="saveEdit()">Salvar Nova Versão</button>
          <button class="secondary" onclick="closeEditModal()">Cancelar</button>
        </div>
        <div id="edit-feedback"></div>
      </div>
    </div>

    <!-- TAB: DOCTOR -->
    <section id="tab-doctor" class="hidden">
      <div class="panel">
        <div class="row" style="justify-content:space-between;margin-bottom:16px;">
          <div>
            <span class="eyebrow">Anti-Entropia &amp; Observabilidade</span>
            <h2 style="margin:4px 0 0;letter-spacing:var(--alex-tracking-heading);">Saúde da Base &amp; Lacunas de Conhecimento</h2>
          </div>
          <button class="secondary" onclick="loadDoctor()">Atualizar Diagnóstico</button>
        </div>
        <div id="doctor-content"></div>
      </div>
    </section>
  </main>

  <footer>
    <strong>Alexandria</strong> by AuronForge <span class="gold-dot">·</span>
    Parte do ecossistema <strong>AuronForge AI Hub</strong> (Ultron · Minerva · Alexandria)
  </footer>

  <script>
    let selectedKb = "";

    function applyTheme(theme) {
      document.documentElement.setAttribute("data-theme", theme);
      localStorage.setItem("alexandria-theme", theme);
      document.getElementById("theme-btn").textContent = theme === "dark" ? "Modo Claro" : "Modo Escuro";
    }
    function toggleTheme() {
      const current = document.documentElement.getAttribute("data-theme") || "light";
      applyTheme(current === "dark" ? "light" : "dark");
    }
    applyTheme(localStorage.getItem("alexandria-theme") || "light");

    function showTab(name, btn) {
      document.querySelectorAll("main > section").forEach(s => s.classList.add("hidden"));
      document.getElementById("tab-" + name).classList.remove("hidden");
      document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
      if (btn) btn.classList.add("active");
      if (name === "doctor") loadDoctor();
      if (name === "inbox") loadInbox();
      if (name === "mcp") loadTokens();
      if (name === "obsidian") loadObsidian();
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
      list.innerHTML = `<div class="kb-item ${selectedKb === "" ? "active" : ""}" onclick="selectKb('')">
        <strong>Todas as Knowledge Bases</strong><small>kb://* • busca unificada</small></div>`;
      select.innerHTML = "";
      data.knowledgeBases.forEach(kb => {
        list.innerHTML += `<div class="kb-item ${selectedKb === kb.slug ? "active" : ""}" onclick="selectKb('${kb.slug}')">
          <strong>${escapeHtml(kb.name)}</strong>
          <small>kb://${escapeHtml(kb.slug)} • ${escapeHtml(kb.kind)}</small>
        </div>`;
        if (!kb.readOnly) {
          select.innerHTML += `<option value="${escapeHtml(kb.slug)}">${escapeHtml(kb.name)} (kb://${escapeHtml(kb.slug)})</option>`;
        }
      });
    }

    function selectKb(slug) {
      selectedKb = slug;
      loadKbs();
      runSearch();
    }

    function searchByWikilink(title) {
      document.getElementById("search-q").value = title;
      runSearch();
    }

    function prefillFaqFromGap(query) {
      showTab("create", document.querySelectorAll(".tab-btn")[1]);
      document.getElementById("new-kb").value = "faqs";
      document.getElementById("new-type").value = "faq";
      document.getElementById("new-title").value = query;
      document.getElementById("new-body").focus();
    }

    async function runSearch() {
      const q = document.getElementById("search-q").value;
      const type = document.getElementById("search-type").value;
      const params = new URLSearchParams({ q, kb: selectedKb, type, detail: "full" });
      const res = await fetch("/api/search?" + params.toString());
      const data = await res.json();
      const container = document.getElementById("results");
      if (!data.results.length) {
        container.innerHTML = `
          <div class="empty-state alexandria-blueprint-grid">
            <h3>Nenhum conhecimento encontrado</h3>
            <p>A busca <code>${escapeHtml(q || "*")}</code> foi registrada em <strong>Saúde &amp; Lacunas</strong> para ajudar você a descobrir novas dúvidas e conteúdos faltantes.</p>
            ${q ? `<button class="primary" onclick="prefillFaqFromGap('${escapeHtml(q).replace(/'/g, "\\'")}')">Criar FAQ a partir desta dúvida</button>` : ""}
          </div>`;
        return;
      }
      window.__docsById = {};
      data.results.forEach(doc => { window.__docsById[doc.id] = doc; });
      container.innerHTML = data.results.map(doc => `
        <div class="doc-card">
          <div class="doc-header">
            <div>
              <span class="eyebrow mono">kb://${escapeHtml(doc.kb)}</span>
              <h3 class="doc-title">${escapeHtml(doc.title)}</h3>
              <div class="meta">
                <span class="pill ${doc.status}">${statusLabel(doc.status)}</span>
                <span class="pill kind-${doc.type}">[${doc.type}]</span>
                ${(doc.tags || []).map(t => `<span class="pill mono">#${escapeHtml(t)}</span>`).join("")}
                ${(doc.wikilinks || []).map(l => `<span class="wikilink-chip" onclick="searchByWikilink('${escapeHtml(l).replace(/'/g, "\\'")}')">[[${escapeHtml(l)}]]</span>`).join("")}
              </div>
            </div>
            <div class="row">
              <button class="secondary" onclick="openEditModalById('${escapeHtml(doc.id).replace(/'/g, "\\'")}')">Editar</button>
              <button class="secondary" onclick="setStatus('${doc.id}', 'validated')">Validar</button>
              <button class="secondary" onclick="setStatus('${doc.id}', 'canonical')">Tornar Canônico</button>
              ${doc.type !== 'playbook' ? `<button class="secondary" onclick="promoteToPlaybook('${doc.id}', '${escapeHtml(doc.title).replace(/'/g, "\\'")}')">→ Playbook</button>` : ""}
              <button class="secondary" onclick="setStatus('${doc.id}', 'deprecated')">Depreciar</button>
            </div>
          </div>
          <div class="doc-body">${escapeHtml(doc.body || doc.summary || "")}</div>
          <div class="row" style="justify-content:space-between;margin-top:10px;">
            <div class="row">
              <button class="secondary" onclick="sendFeedback('${doc.id}', 'helpful')">👍 Útil (${(doc.feedback && doc.feedback.helpful) || 0})</button>
              <button class="secondary" onclick="sendFeedback('${doc.id}', 'outdated')">⚠ Desatualizado (${(doc.feedback && doc.feedback.outdated) || 0})</button>
              <button class="secondary" onclick="sendFeedback('${doc.id}', 'failed')">✕ Falhou (${(doc.feedback && doc.feedback.failed) || 0})</button>
            </div>
            ${(doc.backlinks && doc.backlinks.length) ? `<div class="row" style="font-size:0.78rem;color:var(--alex-text-muted);">Referenciado por: ${doc.backlinks.map(b => `<span class="wikilink-chip" onclick="searchByWikilink('${escapeHtml(b.title).replace(/'/g, "\\'")}')">[[${escapeHtml(b.title)}]]</span>`).join(" ")}</div>` : ""}
          </div>
        </div>
      `).join("");
    }

    async function sendFeedback(id, outcome) {
      await fetch("/api/documents/feedback", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ id, outcome })
      });
      runSearch();
    }

    async function promoteToPlaybook(sourceId, sourceTitle) {
      const title = prompt("Título do novo Playbook consolidado:", "Playbook — " + sourceTitle);
      if (!title) return;
      await fetch("/api/documents/promote", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ sourceIds: [sourceId], title })
      });
      await loadInbox();
      runSearch();
    }

    async function registerKb() {
      const fb = document.getElementById("kb-feedback");
      const payload = {
        slug: document.getElementById("kb-slug").value.trim(),
        name: document.getElementById("kb-name").value.trim(),
        kind: document.getElementById("kb-kind").value,
        path: document.getElementById("kb-path").value.trim()
      };
      const res = await fetch("/api/kbs", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      if (!res.ok) {
        fb.innerHTML = `<div class="alert err">${escapeHtml(data.error || "Erro ao registrar KB")}</div>`;
        return;
      }
      fb.innerHTML = `<div class="alert ok">KB registrada! ${data.sync.indexed} docs indexados.</div>`;
      await loadKbs();
      runSearch();
    }

    async function loadInbox() {
      const [draftRes, propRes] = await Promise.all([fetch("/api/drafts"), fetch("/api/proposals")]);
      const drafts = (await draftRes.json()).drafts || [];
      const proposals = (await propRes.json()).proposals || [];
      document.getElementById("draft-badge").textContent = drafts.length + proposals.length;

      const propContainer = document.getElementById("proposals-list");
      propContainer.innerHTML = proposals.length
        ? `<h3 style="margin:0 0 10px;letter-spacing:var(--alex-tracking-heading);">Propostas de Atualização de Playbooks (${proposals.length})</h3>` +
          proposals.map(p => `
            <div class="doc-card" style="border-color:var(--alex-accent);">
              <div class="doc-header">
                <div>
                  <span class="eyebrow mono">${escapeHtml(p.docId)} • ${escapeHtml(p.id)}</span>
                  <h3 class="doc-title">${escapeHtml(p.proposedTitle)}</h3>
                  ${p.reason ? `<p style="margin:0 0 8px;font-size:0.84rem;color:var(--alex-text-secondary);">Motivo: ${escapeHtml(p.reason)}</p>` : ""}
                </div>
                <div class="row">
                  <button class="primary" onclick="resolveProposal('${p.id}', 'approved')">Aprovar &amp; Aplicar</button>
                  <button class="secondary" onclick="resolveProposal('${p.id}', 'rejected')">Rejeitar</button>
                </div>
              </div>
              <pre class="code" style="margin-top:8px;">${renderDiffHtml(p.diff)}</pre>
            </div>
          `).join("")
        : "";

      const container = document.getElementById("inbox-list");
      if (!drafts.length && !proposals.length) {
        container.innerHTML = `<div class="empty-state alexandria-blueprint-grid">
          <h3>✓ Inbox zerada</h3>
          <p>Nenhuma proposta ou rascunho pendente de curadoria. Tudo validado ou canônico.</p>
        </div>`;
        return;
      }
      container.innerHTML = drafts.length
        ? `<h3 style="margin:0 0 10px;letter-spacing:var(--alex-tracking-heading);">Rascunhos Capturados (${drafts.length})</h3>` +
          drafts.map(doc => `
            <div class="doc-card">
              <div class="doc-header">
                <div>
                  <span class="eyebrow mono">kb://${escapeHtml(doc.kb)} • ${escapeHtml(doc.id)}</span>
                  <h3 class="doc-title">${escapeHtml(doc.title)}</h3>
                  <div class="meta">
                    <span class="pill draft">○ draft</span>
                    <span class="pill kind-${doc.type}">[${doc.type}]</span>
                  </div>
                </div>
                <div class="row">
                  <button class="primary" onclick="setStatus('${doc.id}', 'validated').then(loadInbox)">Aprovar (Validado)</button>
                  <button class="secondary" onclick="setStatus('${doc.id}', 'canonical').then(loadInbox)">Tornar Canônico</button>
                  <button class="secondary" onclick="setStatus('${doc.id}', 'deprecated').then(loadInbox)">Descartar</button>
                </div>
              </div>
              <div class="doc-body">${escapeHtml(doc.body || "")}</div>
            </div>
          `).join("")
        : "";
    }

    async function setStatus(id, status) {
      let reason = undefined;
      let supersededBy = undefined;
      if (status === "deprecated") {
        reason = prompt("Motivo da depreciação (opcional):", "Substituído por versão mais recente") || undefined;
        supersededBy = prompt("ID do documento substituto (opcional, ex: playbooks/novo-guia):", "") || undefined;
      }
      await fetch("/api/documents/status", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ id, status, reason, supersededBy })
      });
      runSearch();
    }

    function renderDiffHtml(diffText) {
      return escapeHtml(diffText || "(sem alterações de texto)").split("\\n").map(line => {
        if (line.startsWith("+") && !line.startsWith("+++")) return `<div style="color:#34d399;">${line}</div>`;
        if (line.startsWith("-") && !line.startsWith("---")) return `<div style="color:#f87171;">${line}</div>`;
        if (line.startsWith("@@")) return `<div style="color:#71d1f6;">${line}</div>`;
        return `<div>${line}</div>`;
      }).join("");
    }

    async function resolveProposal(id, decision) {
      await fetch("/api/proposals/resolve", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ id, decision })
      });
      await loadInbox();
      runSearch();
    }

    async function createDoc(force = false) {
      const fb = document.getElementById("create-feedback");
      const forceBtn = document.getElementById("force-save-btn");
      const payload = {
        kb: document.getElementById("new-kb").value,
        type: document.getElementById("new-type").value,
        title: document.getElementById("new-title").value.trim(),
        body: document.getElementById("new-body").value.trim(),
        tags: document.getElementById("new-tags").value.split(",").map(s => s.trim()).filter(Boolean),
        force
      };
      const res = await fetch("/api/documents", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      if (res.status === 409 && data.duplicateDetected) {
        forceBtn.classList.remove("hidden");
        const candList = (data.candidates || []).map(c => `<li><code>${escapeHtml(c.id)}</code> — ${escapeHtml(c.title)} (similaridade ${Math.round(c.similarity * 100)}%)</li>`).join("");
        fb.innerHTML = `<div class="alert err"><strong>Possível duplicata detectada:</strong> ${escapeHtml(data.error)}<ul style="margin:6px 0 0 18px;">${candList}</ul></div>`;
        return;
      }
      forceBtn.classList.add("hidden");
      if (!res.ok) {
        fb.innerHTML = `<div class="alert err">${escapeHtml(data.error || "Erro ao salvar")}</div>`;
        return;
      }
      fb.innerHTML = `<div class="alert ok">Registrado em <code>${escapeHtml(data.document.id)}</code> como <strong>○ draft</strong> em Markdown Obsidian-Native.</div>`;
      document.getElementById("new-title").value = "";
      document.getElementById("new-body").value = "";
      loadInbox();
      runSearch();
    }

    async function syncAll() {
      await fetch("/api/sync", { method: "POST" });
      runSearch();
    }

    function toggleObsInboxField() {
      const mode = document.getElementById("obs-mode").value;
      document.getElementById("obs-inbox-wrap").classList.toggle("hidden", mode !== "readwrite");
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
                <strong>${escapeHtml(v.name)}</strong> ${v.isOpen ? '<span class="pill canonical">aberto no Obsidian</span>' : ''}
                <div class="mono" style="font-size:0.75rem;color:var(--alex-text-muted);word-break:break-all;">${escapeHtml(v.path)}</div>
              </div>
              <button class="primary" onclick='pickDiscoveredVault(${JSON.stringify(v.name)}, ${JSON.stringify(v.path)})'>Selecionar</button>
            </div>
          `).join("")
        : `<div class="empty-state alexandria-blueprint-grid" style="padding:20px;">
            <p style="margin:0;">Nenhum vault detectado automaticamente em <code>obsidian.json</code>. Informe o caminho da pasta ao lado para conectar manualmente.</p>
          </div>`;

      document.getElementById("obs-connected").innerHTML = connected.length
        ? connected.map(kb => `
            <div class="doc-card" style="padding:12px 14px;">
              <div class="row" style="justify-content:space-between;">
                <div>
                  <span class="eyebrow mono">kb://${escapeHtml(kb.slug)}</span>
                  <strong style="display:block;font-size:0.96rem;">${escapeHtml(kb.name)}</strong>
                  <div class="mono" style="font-size:0.74rem;color:var(--alex-text-muted);word-break:break-all;">${escapeHtml(kb.path)}</div>
                  <div class="meta" style="margin-top:6px;margin-bottom:0;">
                    <span class="pill canonical">${kb.indexedCount || 0} notas indexadas</span>
                    <span class="pill">${kb.readOnly ? "Somente Leitura" : "Leitura + Escrita (" + escapeHtml(kb.inboxFolder || "raiz") + ")"}</span>
                  </div>
                </div>
                <div class="row">
                  <button class="secondary" onclick="syncObsidianKb('${kb.slug}')">Sincronizar</button>
                  <button class="secondary" onclick="viewObsidianKb('${kb.slug}')">Ver Notas</button>
                  <button class="secondary" onclick="disconnectObsidianKb('${kb.slug}')">Desconectar</button>
                </div>
              </div>
            </div>
          `).join("")
        : `<p style="color:var(--alex-text-muted);font-size:0.86rem;">Nenhum Vault do Obsidian conectado ainda.</p>`;
    }

    async function inspectObsidianVault() {
      const out = document.getElementById("obs-inspect-result");
      const vaultPath = document.getElementById("obs-path").value.trim();
      const ignoreFolders = document.getElementById("obs-ignore").value.split(",").map(s => s.trim()).filter(Boolean);
      const res = await fetch("/api/obsidian/inspect", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ path: vaultPath, ignoreFolders })
      });
      const data = await res.json();
      if (!res.ok || !data.valid) {
        out.innerHTML = `<div class="alert err">${escapeHtml(data.error || "Pasta inválida")}</div>`;
        return;
      }
      if (!document.getElementById("obs-name").value.trim()) {
        document.getElementById("obs-name").value = data.name;
      }
      if (!document.getElementById("obs-slug").value.trim()) {
        document.getElementById("obs-slug").value = "obsidian-" + slugifyClient(data.name);
      }
      out.innerHTML = `<div class="alert ok">
        <strong>✓ Pasta válida:</strong> ${data.markdownCount} notas <code>.md</code> encontradas
        ${data.hasObsidianDir ? "· pasta <code>.obsidian/</code> detectada" : "· pasta Markdown comum"}
        ${(data.topFolders && data.topFolders.length) ? `<div style="margin-top:4px;font-size:0.8rem;">Subpastas: <code>${escapeHtml(data.topFolders.join(", "))}</code></div>` : ""}
      </div>`;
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
        fb.innerHTML = `<div class="alert err">Preencha o caminho da pasta, o nome e o slug do Vault.</div>`;
        return;
      }
      const res = await fetch("/api/kbs", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ slug, name, path: vaultPath, kind: "obsidian", readOnly, inboxFolder, ignoreFolders })
      });
      const data = await res.json();
      if (!res.ok) {
        fb.innerHTML = `<div class="alert err">${escapeHtml(data.error || "Erro ao conectar Vault")}</div>`;
        return;
      }
      fb.innerHTML = `<div class="alert ok"><strong>Obsidian sincronizado!</strong> ${data.sync.indexed} notas indexadas em <code>kb://${escapeHtml(slug)}</code>.${(data.sync.skippedForSecrets && data.sync.skippedForSecrets.length) ? ` (${data.sync.skippedForSecrets.length} arquivo(s) ignorados pelo Secret Scanner)` : ""}</div>`;
      await loadKbs();
      await loadObsidian();
      runSearch();
    }

    async function syncObsidianKb(slug) {
      await fetch("/api/sync", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ kb: slug })
      });
      loadObsidian();
      runSearch();
    }

    function viewObsidianKb(slug) {
      selectedKb = slug;
      showTab("explore", document.querySelectorAll(".tab-btn")[0]);
      loadKbs();
      runSearch();
    }

    async function disconnectObsidianKb(slug) {
      if (!confirm("Desconectar este Vault da Alexandria? Seus arquivos no Obsidian NÃO serão apagados.")) return;
      await fetch("/api/obsidian/disconnect", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ slug })
      });
      if (selectedKb === slug) selectedKb = "";
      await loadKbs();
      await loadObsidian();
      runSearch();
    }

    let editingDocId = null;
    function openEditModalById(id) {
      const doc = (window.__docsById || {})[id];
      if (doc) openEditModal(doc);
    }
    function openEditModal(doc) {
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
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") closeEditModal();
    });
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
      if (!res.ok) {
        fb.innerHTML = `<div class="alert err">${escapeHtml(data.error || "Erro ao atualizar")}</div>`;
        return;
      }
      closeEditModal();
      runSearch();
    }

    async function loadTokens() {
      const res = await fetch("/api/tokens");
      const data = await res.json();
      const tokens = data.tokens || [];
      document.getElementById("tok-list").innerHTML = tokens.length
        ? tokens.map(t => `
            <div class="gap-row">
              <div>
                <strong>${escapeHtml(t.name)}</strong> <code class="pill">${escapeHtml(t.prefix)}</code>
                <div style="font-size:0.76rem;color:var(--alex-text-muted);">KBs: <code>${escapeHtml(t.allowedKbs.join(", "))}</code> · Permissões: <code>${escapeHtml(t.permissions.join(", "))}</code></div>
              </div>
              <button class="secondary" onclick="revokeToken('${t.id}')">Revogar</button>
            </div>
          `).join("")
        : `<p style="color:var(--alex-text-muted);font-size:0.84rem;">Nenhum token criado ainda (acesso local direto ativo).</p>`;
    }

    async function createToken() {
      const name = document.getElementById("tok-name").value.trim();
      const allowedKbs = document.getElementById("tok-kbs").value.split(",").map(s => s.trim()).filter(Boolean);
      const permissions = document.getElementById("tok-perms").value.split(",");
      const res = await fetch("/api/tokens", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ name, allowedKbs, permissions })
      });
      const data = await res.json();
      if (!res.ok) {
        document.getElementById("tok-created").innerHTML = `<div class="alert err">${escapeHtml(data.error)}</div>`;
        return;
      }
      document.getElementById("tok-created").innerHTML = `<div class="alert ok">Token criado (copie agora): <code style="user-select:all;">${escapeHtml(data.token)}</code></div>`;
      document.getElementById("mcp-bearer").value = data.token;
      document.getElementById("tok-name").value = "";
      loadTokens();
    }

    async function revokeToken(id) {
      await fetch("/api/tokens/revoke", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ id })
      });
      loadTokens();
    }

    async function callMcpPreset(method, params) {
      const out = document.getElementById("mcp-output");
      out.textContent = "Executando chamada MCP...";
      const headers = {"Content-Type": "application/json"};
      const bearer = document.getElementById("mcp-bearer").value.trim();
      if (bearer) headers["Authorization"] = "Bearer " + bearer;
      const res = await fetch("/mcp", {
        method: "POST",
        headers,
        body: JSON.stringify({ jsonrpc: "2.0", id: Date.now(), method, params })
      });
      const data = await res.json();
      out.textContent = JSON.stringify(data, null, 2);
    }

    async function loadDoctor() {
      const [docRes, anaRes] = await Promise.all([fetch("/api/doctor"), fetch("/api/analytics")]);
      const d = await docRes.json();
      const a = await anaRes.json();
      const gapsHtml = (d.recentZeroResultQueries || []).length
        ? d.recentZeroResultQueries.map(q => `
            <div class="gap-row">
              <div>
                <strong class="mono">${escapeHtml(q.query)}</strong>
                <div style="font-size:0.76rem;color:var(--alex-text-muted);">${escapeHtml(q.createdAt)}</div>
              </div>
              <button class="secondary" onclick="prefillFaqFromGap('${escapeHtml(q.query).replace(/'/g, "\\'")}')">Criar FAQ a partir desta dúvida</button>
            </div>
          `).join("")
        : `<p style="color:var(--alex-text-muted);font-size:0.88rem;">Nenhuma lacuna registrada até o momento.</p>`;

      const reviewHtml = (d.needsReview || []).length
        ? d.needsReview.map(item => `
            <div class="gap-row">
              <div>
                <strong class="mono">${escapeHtml(item.title)}</strong>
                <div style="font-size:0.76rem;color:var(--alex-text-muted);">kb://${escapeHtml(item.kb)} • 👍 ${item.helpful} · ⚠ ${item.outdated} · ✕ ${item.failed}</div>
              </div>
              <button class="secondary" onclick="setStatus('${item.id}', 'deprecated').then(loadDoctor)">Depreciar</button>
            </div>
          `).join("")
        : `<p style="color:var(--alex-text-muted);font-size:0.88rem;">Nenhum item sinalizado como desatualizado ou com falha.</p>`;

      const topHitsHtml = (a.topHits || []).length
        ? a.topHits.map(h => `
            <div class="gap-row">
              <div><strong>${escapeHtml(h.title)}</strong> <span class="pill kind-${h.type}">[${h.type}]</span> <span class="pill mono">kb://${escapeHtml(h.kb)}</span></div>
              <strong class="mono" style="color:var(--alex-accent);">${h.hits} hits</strong>
            </div>
          `).join("")
        : `<p style="color:var(--alex-text-muted);font-size:0.88rem;">Ainda sem acessos via MCP registrados.</p>`;

      document.getElementById("doctor-content").innerHTML = `
        <div class="stat-grid">
          <div class="stat"><strong style="color:${d.healthy ? 'var(--alex-status-canonical)' : 'var(--alex-status-blocked)'};">${d.healthy ? "✓ Saudável" : "✕ Atenção"}</strong><span>Status do Workspace</span></div>
          <div class="stat"><strong>${d.totalDocuments}</strong><span>Documentos em ${d.totalKnowledgeBases} KBs</span></div>
          <div class="stat"><strong style="color:var(--alex-accent);">${a.queries.resolutionRatePct}%</strong><span>Taxa de Resolução (${a.queries.total} buscas)</span></div>
          <div class="stat"><strong style="color:var(--alex-status-draft);">${d.draftDocuments}</strong><span>Drafts na Inbox</span></div>
        </div>
        <h3 style="margin-bottom:10px;letter-spacing:var(--alex-tracking-heading);">Top Hits (Conhecimento Mais Consultado)</h3>
        ${topHitsHtml}
        <h3 style="margin:18px 0 10px;letter-spacing:var(--alex-tracking-heading);">Itens Sinalizados para Revisão (Feedback Anti-Entropia)</h3>
        ${reviewHtml}
        <h3 style="margin:18px 0 10px;letter-spacing:var(--alex-tracking-heading);">Buscas Sem Resultado (Lacunas &amp; Dúvidas)</h3>
        ${gapsHtml}
        <h3 style="margin:18px 0 10px;letter-spacing:var(--alex-tracking-heading);">Wikilinks Quebrados</h3>
        <pre class="code">${escapeHtml(JSON.stringify(d.brokenWikilinks, null, 2))}</pre>
      `;
    }

    function escapeHtml(str) {
      return String(str).replace(/[&<>"']/g, m => ({ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }[m]));
    }

    loadKbs().then(() => { runSearch(); loadInbox(); });
  </script>
</body>
</html>
"""
