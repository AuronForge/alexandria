# Documentação — Alexandria *by AuronForge*

> **Conhecimento preservado. Luz para cada decisão.**  
> Módulo de Memória, Playbooks, Knowledge Bases e Obsidian Second Brain do **AuronForge AI Hub** (ao lado de **Ultron** e **Minerva**).

## Índice Geral

| Documento | Descrição |
| :--- | :--- |
| [Discovery, MVP & Mapa de Priorização](./discovery.md) | Visão do produto, capacidades, requisitos (RF/RNF), recorte do MVP, 5 Épicos, 18 Histórias de Usuário e ondas de entrega. |
| [Roadmap de Produto & Evolução Técnica](./roadmap.md) | Horizontes de evolução da `v1.0` até `v3.0` (Go-Live/DX, Embeddings/Busca Híbrida, Integração Ultron/Minerva, PostgreSQL+pgvector e KPIs). |
| [Planilha de Acompanhamento do Roadmap](./alexandria_roadmap_tracker.xlsx) | Planilha Excel (`.xlsx`) com Dashboard automático (fórmulas `COUNTIF`/`COUNTIFS`), 24 iniciativas com filtros/dropdowns e aba de KPIs. |
| [Arquitetura da Solução](./solution-architecture.md) | Topologia poliglota *Multi-Repo Ready*, componentes do Core Python, camada MCP, Obsidian-Native, segurança, telemetria e roadmap técnico. |
| [Guia Rápido — Rodar Localmente](./local-setup.md) | Comandos prontos para subir Web UI (`:4303`), MCP `stdio`, CLI, Gateway Web (`:3087`) e testes locais. |
| [Guia de Uso Completo](./usage-guide.md) | Como operar a Web UI, conectar Vaults do Obsidian, usar a CLI, o SDK TypeScript, o servidor MCP (`stdio` e `Streamable HTTP`), Tokens por KB, `.alexandriaignore` e `export`/`import`. |
| [Contratos JSON Schema](../contracts/README.md) | Schemas canônicos compartilhados entre Python e TypeScript. |

## Registros de Decisão Arquitetural (ADRs)

| ADR | Título | Status |
| :--- | :--- | :---: |
| [ADR-001](./adrs/ADR-001-local-first-pluggable-storage.md) | Persistência Local-First (Markdown + SQLite FTS5) com Backend Plugável para PostgreSQL + pgvector | Aceita |
| [ADR-002](./adrs/ADR-002-mcp-first-protocol-and-scoped-http.md) | Arquitetura MCP-First (`stdio` + `Streamable HTTP` com Tokens Bearer por Knowledge Base) | Aceita |
| [ADR-003](./adrs/ADR-003-polyglot-monorepo-multi-repo-ready.md) | Monorepo Poliglota (Python Core + TypeScript SDK/CLI/Web) Preparado para Multi-Repo | Aceita |
| [ADR-004](./adrs/ADR-004-obsidian-native-and-anti-entropy.md) | Padrão Obsidian-Native (`[[wikilinks]]`, YAML Frontmatter) e Ciclo Anti-Entropia | Aceita |
| [ADR-005](./adrs/ADR-005-evolutionary-search-bm25-to-embeddings.md) | Busca Evolutiva: BM25 + Grafo de Links no MVP e Embeddings Plugáveis no Roadmap | Aceita |
