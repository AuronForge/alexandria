# Changelog

Todas as mudanças notáveis da **Alexandria *by AuronForge*** serão documentadas neste arquivo.

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e o versionamento segue rigorosamente [Semantic Versioning (SemVer)](https://semver.org/lang/pt-BR/).

---

## [Unreleased]

### Added
- Guia de contribuição com regras de **Conventional Commits** e **SemVer** (`CONTRIBUTING.md`).
- Hook Git `.githooks/commit-msg` para validação automática de Semantic Commits.

---

## [1.0.0] - 2026-12-27

### Added
- **Fundação Local-First & Obsidian-Native (`alexandria-core`):**
  - Persistência em arquivos Markdown + YAML frontmatter com índice SQLite FTS5 reconstruível.
  - 4 tipos nativos de conhecimento: `playbook`, `learning`, `reference` e `faq`.
  - Parser Obsidian (`[[wikilinks]]`, `#tags`, frontmatter), Backlinks, auto-descoberta (`obsidian.json`), inspeção de pasta, modo `readOnly`/`readWrite` (`_alexandria-inbox`), `ignoreFolders`, `.alexandriaignore` e `export`/`import` em `.zip`.
  - `Secret Scanner` bloqueando credenciais e chaves antes de persistir ou indexar.
- **Servidor MCP-First (`stdio` + `Streamable HTTP`):**
  - Entrypoint standalone `run_mcp.py` com suporte UTF-8 em `stdio` e `ALEXANDRIA_WORKSPACE`.
  - Transporte `Streamable HTTP` (`POST /mcp` com `Mcp-Session-Id`) e autenticação Bearer (`alx_...`) com escopo por Knowledge Base (`allowedKbs` + `permissions`).
  - **12 Tools MCP:** `list_knowledge_bases`, `search_knowledge`, `get_playbook`, `get_project_briefing`, `answer_faq`, `record_learning`, `record_faq`, `save_reference_note`, `report_outcome`, `promote_to_playbook`, `propose_playbook_update` e `sync_knowledge_bases`.
  - **Resources** (`kb://`, `playbook://`, `memory://`, `faq://`, `project://{id}/briefing`) e **3 Prompts**.
- **Ciclo Anti-Entropia & Telemetria:**
  - Feedback de eficácia (`helpful`, `outdated`, `failed`), deduplicação lexical na captura, propostas de atualização de playbooks com diff na Inbox e depreciação com `deprecated_reason` e `superseded_by`.
  - Telemetria (`analytics()`) com Top Hits, taxa de resolução de buscas e lacunas (*zero-result queries*).
- **SDK, CLI, Web UI & Branding *AuronForge AI Hub*:**
  - `packages/alexandria-sdk` e `packages/alexandria-cli` (TypeScript com banner ANSI oficial).
  - `apps/alexandria-web` (BFF desacoplado Multi-Repo Ready).
  - Web UI unificada ao padrão visual de **Ultron** e **Minerva** (Dark/Light Mode, `Ctrl K`, logos *Pharos Codex*).
- **Documentação Completa (`docs/`):**
  - Discovery, Arquitetura da Solução, Guia de Uso, Roadmap (`v1.0` a `v3.0`), Planilha de Acompanhamento (`alexandria_roadmap_tracker.xlsx`) e `ADR-001` a `ADR-005`.
