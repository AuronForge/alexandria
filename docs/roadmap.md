# Alexandria *by AuronForge* — Roadmap de Produto & Evolução Técnica

> **Visão:** Consolidar a **Alexandria** como a camada viva de **Memória, Playbooks, Knowledge Bases e Obsidian Second Brain** do **AuronForge AI Hub** — começando **Local-First** para uso individual e evoluindo sem rupturas até **Busca Semântica Híbrida**, **Integração Nativa Ultron/Minerva** e **Servidor Centralizado (`PostgreSQL + pgvector`)** para times.

---

## 1. Visão Macro dos Horizontes

```mermaid
flowchart LR
    V10["v1.0 — MVP Estável ✅\nLocal-First, Obsidian-Native,\nMCP (12 tools), Anti-Entropia,\nUI Unificada AuronForge"]
    V11["v1.1 — Go-Live, Grafo & DX\nCI/CD, Auto-Watch Obsidian,\nMotor de Grafo Estrutural,\nPreview Markdown"]
    V12["v1.2 — Inteligência Semântica\nEmbeddings Plugáveis,\nBusca Híbrida + GraphRAG,\nDeduplicação Semântica"]
    V20["v2.0 — AuronForge AI Hub\nIntegração Nativa Ultron\n+ Publicação Minerva\n+ Auto-Curadoria"]
    V30["v3.0 — Escala & Times\nPostgreSQL + pgvector,\nRBAC por KB, Sync Nuvem,\nConectores Externos"]

    V10 --> V11 --> V12 --> V20 --> V30
```

---

## 2. Linha de Base Atual — `v1.0.0` (Concluído ✅)

- **Fundação Local-First & Obsidian-Native:** Markdown + YAML frontmatter como fonte de verdade, SQLite FTS5 reconstruível, 4 tipos nativos (`playbook`, `learning`, `reference`, `faq`), `[[wikilinks]]`, backlinks, auto-descoberta/inspeção de Vaults do Obsidian, `.alexandriaignore` e `export`/`import` em `.zip`.
- **MCP-First Completo:** `stdio` (`run_mcp.py`) e `Streamable HTTP` (`POST /mcp` com `Mcp-Session-Id` e tokens Bearer `alx_...` com escopo por KB); **12 Tools**, **5 Resources** e **3 Prompts**.
- **Ciclo Anti-Entropia & Segurança:** Secret Scanner, deduplicação lexical, `report_outcome` (`helpful`/`outdated`/`failed`), `promote_to_playbook`, `propose_playbook_update` com diff colorido na Inbox e `deprecated` com `superseded_by`.
- **Identidade & Documentação:** UI unificada ao padrão **AuronForge AI Hub** (Ultron + Minerva), CLI ANSI, SDK TypeScript, `apps/alexandria-web` desacoplado, `docs/` completo e `ADR-001` a `ADR-005`.

---

## 3. Horizonte 1 — `v1.1` (Go-Live Pessoal, DX & Visualização)

**Objetivo:** Eliminar qualquer atrito no uso diário com o Obsidian e preparar o repositório para distribuição contínua.

| Iniciativa | Descrição | Valor | Prioridade |
| :--- | :--- | :---: | :---: |
| **Release `v1.0.1` + GitHub + CI** | Merge da UI unificada na `main`, push para GitHub e pipeline GitHub Actions rodando testes Python (`unittest`) e TypeScript (`node --test`) a cada PR. | Alto | Must |
| **File Watcher para Obsidian** | Monitoramento reativo (watchdog/polling leve) de Vaults conectados para reindexar automaticamente ao salvar uma nota no Obsidian. | Alto | Must |
| **Editor Markdown com Preview** | Preview renderizado lado a lado (incluindo blocos de código, tabelas e `[[wikilinks]]` clicáveis) no modal de edição e criação. | Médio | Should |
| **Motor de Grafo de Conhecimento (Estrutural)** | Construção automática de grafos a partir das relações entre arquivos, notas, `[[wikilinks]]`, `#tags`, Espaços de Projetos, `superseded_by` e origem de playbooks (`promoted_from`), com endpoint `/api/graph`, MCP Tool de travessia (`traverse_graph`) e visualizador interativo sobre *Blueprint Grid*. | Muito Alto | Must |
| **Empacotamento CLI / MCP** | Publicação/instalação simplificada (`pip install -e` + binário `alexandria` no PATH) e assistente `alexandria setup-mcp` para configurar IDEs em 1 comando. | Alto | Should |

---

## 4. Horizonte 2 — `v1.2` (Inteligência Semântica & Busca Híbrida)

**Objetivo:** Ativar recuperação por significado mesmo quando o usuário ou agente não usa as palavras exatas da nota, preservando privacidade Local-First.

| Iniciativa | Descrição | Valor | Prioridade |
| :--- | :--- | :---: | :---: |
| **Embeddings Plugáveis (`EmbeddingProvider`)** | Implementar adaptador **100% local** (`fastembed` / ONNX, zero custo, offline) como padrão e adaptador opcional via API (Gemini / OpenAI) configurável por KB. | Muito Alto | Must |
| **Chunking Semântico por Headings** | Quebrar documentos longos de referência e notas extensas do Obsidian por seções Markdown (`##`, `###`) preservando contexto do título e da KB. | Alto | Must |
| **Busca Híbrida (BM25 + Vetores com RRF)** | Combinar SQLite FTS5 (exatidão em erros/comandos) + busca vetorial (semântica PT/EN) via *Reciprocal Rank Fusion*, mantendo latência `< 300ms (p95)`. | Muito Alto | Must |
| **Deduplicação Semântica** | Evoluir a detecção de duplicatas na captura de `learning` e `faq` de Jaccard lexical para similaridade vetorial com sugestão de merge assistido. | Alto | Should |
| **Arestas Semânticas & GraphRAG** | Inferir relações implícitas entre notas e arquivos via Embeddings (mesmo sem `[[wikilinks]]`), detectar clusters de conhecimento e combinar busca vetorial + travessia de grafo nas respostas MCP. | Muito Alto | Should |
| **Clusterização de Lacunas** | Agrupar *zero-result queries* semelhantes no painel de Telemetria para priorizar criação de FAQs de maior impacto. | Médio | Could |

---

## 5. Horizonte 3 — `v2.0` (Integração Nativa no Ecossistema AuronForge AI Hub)

**Objetivo:** Fechar o ciclo completo entre os 3 pilares do **AuronForge AI Hub**: **Ultron (Motor)**, **Minerva (Palco)** e **Alexandria (Memória)**.

| Iniciativa | Descrição | Valor | Prioridade |
| :--- | :--- | :---: | :---: |
| **Integração Alexandria ↔ Ultron** | Hook automático para o Ultron consultar `get_project_briefing` e playbooks antes de orquestrar subagentes e registrar aprendizados/ADRs ao final das sessões. | Muito Alto | Must |
| **Integração Alexandria ↔ Minerva** | Ação *"Publicar no Minerva"* em 1 clique para transformar Playbooks canônicos e bases de FAQ em páginas elegantes e compartilháveis para clientes/equipes. | Alto | Must |
| **Hub Switcher Unificado** | Seletor rápido no topo para navegar entre **Ultron**, **Minerva** e **Alexandria** com identidade visual e sessão alinhadas. | Médio | Should |
| **Auto-Curadoria Assistida (Opt-in)** | Rotina agendada que analisa itens com feedback negativo, links quebrados e aprendizados recorrentes, sugerindo `propose_playbook_update` na Inbox. | Alto | Should |

---

## 6. Horizonte 4 — `v3.0` (Escala para Times, Servidor Centralizado & Ecossistema)

**Objetivo:** Habilitar uso compartilhado por squads e empresas sem perder a compatibilidade Local-First / Obsidian-Native.

| Iniciativa | Descrição | Valor | Prioridade |
| :--- | :--- | :---: | :---: |
| **Backend Centralizado (`PostgreSQL + pgvector`)** | Implementar `PostgresStorageBackend` sobre a interface `KnowledgeStore` ([ADR-001](./adrs/ADR-001-local-first-pluggable-storage.md)) com busca híbrida escalável. | Muito Alto | Must |
| **Multi-Usuário, Workspaces & RBAC por KB** | Autenticação de usuários (alinhada ao Minerva), papéis (`admin`, `curator`, `contributor`, `reader`) e isolamento estrito entre KBs pessoais e corporativas. | Muito Alto | Must |
| **Sync Híbrido (Obsidian Local ↔ Nuvem)** | Sincronização bidirecional seletiva entre vaults locais do Obsidian e KBs hospedadas no servidor central. | Alto | Should |
| **Conectores Externos** | Ingestão passiva opcional de aprendizados e decisões a partir de GitHub PRs/Issues, Slack, Jira/Linear e Notion. | Médio | Could |
| **Extração Multi-Repo (se necessário)** | Separação dos módulos (`alexandria-contracts`, `alexandria-core`, `alexandria-sdk`, `alexandria-cli`, `alexandria-web`) em repositórios independentes conforme [ADR-003](./adrs/ADR-003-polyglot-monorepo-multi-repo-ready.md). | Médio | Could |

---

## 7. Indicadores de Sucesso (KPIs da Plataforma)

| Indicador | Meta (MVP → v1.2) | Meta (v2.0+) | Como Medir |
| :--- | :---: | :---: | :--- |
| **Latência de consulta MCP (p95)** | `< 300ms` | `< 200ms` (híbrido) | Logs de tempo de resposta do servidor MCP |
| **Taxa de Resolução de Buscas** | `≥ 80%` | `≥ 92%` | `analytics().queries.resolutionRatePct` |
| **Saúde da Inbox (Anti-Entropia)** | `< 15 drafts` pendentes | Curadoria semanal | `doctor().draftDocuments` + propostas pendentes |
| **Taxa de Utilidade (`helpful`)** | `≥ 75%` dos feedbacks | `≥ 85%` | `feedback_logs` (`helpful` vs `failed`/`outdated`) |
| **Zero Vazamento de Credenciais** | `0` segredos persistidos | `0` | Bloqueios do `Secret Scanner` + `.alexandriaignore` |
