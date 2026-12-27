# Alexandria — Arquitetura da Solução

> **Versão:** 1.0.0 (MVP Ondas 1–3 Concluídas)  
> **Direção Arquitetural:** Local-First · MCP-First · Obsidian-Native · Poliglota Multi-Repo Ready

---

## 1. Visão Geral de Componentes

A **Alexandria *by AuronForge*** adota uma arquitetura em camadas com **dono único de domínio** (`services/alexandria-core` em Python) e camadas clientes em TypeScript (`alexandria-sdk`, `alexandria-cli`, `alexandria-web`), conectadas exclusivamente por contratos estáveis (`contracts/`, JSON Bridge e protocolo MCP/HTTP).

```mermaid
flowchart TB
    subgraph Clients["Superfícies de Consumo"]
        AGENTS["Agentes IA (Antigravity, IDEs, Ultron)"]
        OBSIDIAN["Obsidian Desktop (Vault Local)"]
        USER["Curador Humano (Browser / Terminal)"]
    end

    subgraph TS["Camada TypeScript (Node.js 22+)"]
        CLI["packages/alexandria-cli (CLI ANSI)"]
        SDK["packages/alexandria-sdk (Client Tipado)"]
        WEB["apps/alexandria-web (BFF Proxy Independente)"]
    end

    subgraph PY["services/alexandria-core (Python 3.11+ — Zero Deps Obrigatórias)"]
        MCP_STDIO["MCP Server (stdio / run_mcp.py)"]
        HTTP["HTTP Server + Web UI + Streamable HTTP (/mcp)"]
        BRIDGE["Core Bridge (JSON CLI)"]
        AUTH["Bearer Auth (Escopo por KB)"]
        OBS_MGR["Obsidian Parser & Vault Manager"]
        SEC["Secret Scanner + .alexandriaignore"]
        STORE["LocalKnowledgeStore (Markdown + SQLite FTS5)"]
    end

    subgraph Future["Pontos de Extensão (Roadmap)"]
        EMB["EmbeddingProvider (FastEmbed / Gemini / OpenAI)"]
        PG["PostgresStorageBackend (PostgreSQL + pgvector)"]
    end

    AGENTS -->|"MCP stdio"| MCP_STDIO
    AGENTS -->|"MCP Streamable HTTP + Bearer"| HTTP
    USER --> CLI
    USER -->|"http://127.0.0.1:8787"| HTTP
    USER -.->|"http://127.0.0.1:3087"| WEB
    WEB --> HTTP
    CLI --> SDK --> BRIDGE
    OBSIDIAN <-->|"Arquivos .md + YAML + [[wikilinks]]"| STORE

    MCP_STDIO --> STORE
    HTTP --> AUTH --> MCP_STDIO
    HTTP --> STORE
    BRIDGE --> STORE
    STORE --> OBS_MGR
    STORE --> SEC
    STORE -.-> EMB
    STORE -.-> PG
```

---

## 2. Topologia do Monorepo (Preparado para Multi-Repo)

Cada diretório abaixo possui manifest próprio, testes isolados e zero acoplamento implícito de código entre linguagens, permitindo extração imediata para repositórios separados:

```text
alexandria/
├── brand/                          # Logos Pharos Codex (SVG) e Design Tokens (CSS/JSON/Tailwind)
├── contracts/                      # -> futuro repo: alexandria-contracts (JSON Schemas)
├── docs/                           # Discovery, Arquitetura, Guia de Uso e ADRs
├── services/
│   └── alexandria-core/            # -> futuro repo: alexandria-core (Python)
│       ├── pyproject.toml
│       ├── run_mcp.py              # Entrypoint standalone MCP stdio
│       ├── run_http.py             # Entrypoint standalone HTTP + Web UI + Streamable HTTP
│       ├── src/alexandria_core/
│       │   ├── domain/             # Models (KnowledgeBase, KnowledgeDocument, SearchHit, etc.)
│       │   ├── security/           # Secret Scanner (regex) + Auth Bearer (SHA-256 + KB scope)
│       │   ├── obsidian/           # Parser (YAML/[[wikilinks]]/#tags) + Vault Manager (auto-discover/inspect)
│       │   ├── storage/            # Interfaces (KnowledgeStore, EmbeddingProvider) + LocalKnowledgeStore
│       │   ├── mcp_server/         # Servidor MCP JSON-RPC 2.0 (12 Tools, Resources, 3 Prompts)
│       │   ├── http_server/        # API REST + Streamable HTTP /mcp + Web UI Dual-Mode
│       │   └── bridge.py           # Interface JSON estruturada para SDK e CLI TS
│       └── tests/                  # Suite unittest (Core, Obsidian, Secret Scanner, MCP stdio, Auth, Export)
├── packages/
│   ├── alexandria-sdk/             # -> futuro repo: alexandria-sdk (TypeScript)
│   └── alexandria-cli/             # -> futuro repo: alexandria-cli (TypeScript + ANSI banner)
└── apps/
    └── alexandria-web/             # -> futuro repo: alexandria-web (BFF/Web Gateway desacoplado)
```

---

## 3. Modelo de Dados Local-First & Persistência

### 3.1 Fonte de Verdade em Disco (Obsidian-Native)
- **`alexandria.json`:** registra Knowledge Bases (`slug`, `path`, `kind`, `readOnly`, `ignoreFolders`, `inboxFolder`), projetos com KBs montadas (`mountedKbs`) e tokens de acesso (apenas hash SHA-256 + prefixo).
- **Arquivos `.md`:** cada documento é um arquivo Markdown legível com YAML frontmatter (`id`, `title`, `type`, `subtype`, `scope`, `status`, `version`, `tags`, `triggers`, `questions`, `deprecated_reason`, `superseded_by`, `updated_at`).
- **`.alexandriaignore`:** arquivo opcional com padrões glob (estilo `.gitignore`) na raiz do workspace ou da KB.

### 3.2 Índice SQLite Reconstruível (`.alexandria/index.db`)
O banco SQLite é **100% descartável e reconstruível** via `sync_all()` e contém:
- `documents` — metadados estruturados e corpo normalizado.
- `documents_fts` — tabela virtual **SQLite FTS5** (`tokenize='unicode61'`) para busca lexical BM25.
- `wikilinks` — arestas dirigidas (`source_id → target_title`) usadas para backlinks e diagnóstico de links quebrados.
- `feedback_logs` — histórico de eficácia (`helpful`, `outdated`, `failed`) que pondera o ranqueamento e alimenta `needsReview`.
- `query_logs` — histórico de buscas (taxa de resolução e detecção de *zero-result queries*).
- `access_logs` — telemetria de acessos por canal (`mcp`, `web`, `cli`) para **Top Hits**.
- `playbook_proposals` — propostas de atualização pendentes com diff unificado antes de alterar playbooks canônicos.

---

## 4. Segurança, Isolamento e Anti-Entropia

1. **Secret Scanner (`security/secret_scanner.py`):** bloqueia persistência e indexação de chaves AWS, tokens GitHub, OpenAI/Anthropic, Google API Keys, blocos de chaves privadas e atribuições genéricas de `password`/`secret`/`api_key`.
2. **Escopo de Tokens MCP (`security/auth.py`):** tokens `alx_...` são armazenados apenas como hash SHA-256 e filtram leitura/escrita por `allowedKbs` e `permissions` (`read`/`write`) no endpoint `POST /mcp` (`Streamable HTTP` com `Mcp-Session-Id`).
3. **Proteção de Vaults do Obsidian:** Vaults conectados como `readOnly: true` nunca são modificados; no modo `readOnly: false`, novos rascunhos de IAs são isolados na subpasta `inboxFolder` (ex.: `_alexandria-inbox/`). Desconectar um Vault (`remove_kb`) remove apenas o registro e o índice SQLite — **nunca apaga arquivos do disco**.

---

## 5. Evolução Planejada (Roadmap Técnico)

- **Busca Semântica Híbrida (Onda 2+):** implementar adaptadores de `EmbeddingProvider` (local via `fastembed` e/ou API) + chunking + fusão RRF (BM25 + vetores).
- **Servidor Centralizado (Onda 4):** implementar `PostgresStorageBackend` sobre a interface abstrata `KnowledgeStore` usando PostgreSQL + `pgvector`, habilitando multi-usuário/RBAC e sincronização com vaults locais.
