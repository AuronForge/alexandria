# Alexandria — Discovery, MVP e Mapa de Priorização

> **Produto:** Alexandria *by AuronForge*  
> **Proposta:** Plataforma **MCP-First**, **Local-First** e **Obsidian-Native** de Playbooks, Knowledge Bases (Bases de Contexto para IAs), Memória de Aprendizados e Dúvidas de Usuários (FAQ/Q&A).

---

## 1. Problema e Proposta de Valor

Bases de conhecimento tradicionais sofrem de três problemas crônicos:
1. **Fricção de consulta:** humanos e agentes de IA esquecem de consultar aprendizados passados antes de decidir ou codar.
2. **Contexto fragmentado:** playbooks, notas de Second Brain (Obsidian), FAQs e contexto para IAs ficam espalhados e desconectados.
3. **Entropia:** documentação manual envelhece rápido e perde confiabilidade.

A **Alexandria** resolve isso nascendo **MCP-First**: agentes de IA consultam automaticamente as Knowledge Bases montadas antes de agir e registram novos aprendizados/propostas em tempo real, enquanto humanos fazem curadoria rápida (Inbox de Drafts e Propostas com Diff) em arquivos Markdown 100% compatíveis com o Obsidian.

---

## 2. Capacidades Principais (Capabilities)

| ID | Capacidade | Valor Principal |
| :--- | :--- | :--- |
| **C1** | **Knowledge Bases & Context Packs** | Múltiplas bases temáticas (`playbooks`, `learnings`, `context`, `obsidian`, `faqs`) montáveis por projeto. |
| **C2** | **Gestão de Playbooks Vivos** | Procedimentos, checklists e runbooks versionados com propostas de atualização via diff. |
| **C3** | **Memória de Aprendizados** | ADRs, bugfixes, padrões, antipadrões e *gotchas* tipados e rastreáveis. |
| **C4** | **Base de Dúvidas (FAQ / Q&A) & Referências** | Perguntas frequentes com variações, respostas canônicas e detecção de lacunas (*zero-result queries*). |
| **C5** | **Interoperabilidade Obsidian (Second Brain)** | Leitura/sync não destrutivo de Vaults com YAML frontmatter, `#tags`, `[[wikilinks]]` e backlinks. |
| **C6** | **Protocolo MCP Nativo** | 12 Tools, Resources (`kb://`, `playbook://`, `memory://`, `faq://`, `project://.../briefing`) e 3 Prompts em `stdio` e `Streamable HTTP`. |
| **C7** | **Busca Contextual & Deduplicação** | Busca lexical BM25 + ranqueamento por escopo/status/feedback + deduplicação na captura (com hook para Embeddings futuros). |
| **C8** | **Anti-Entropia & Segurança** | Estados (`draft → validated → canonical → deprecated` com `superseded_by`), feedback (`helpful`/`outdated`/`failed`) e Secret Scanner. |

---

## 3. Requisitos Funcionais (RF) e Não Funcionais (RNF)

### Requisitos Funcionais
- **RF01:** Criar, configurar e montar múltiplas Knowledge Bases por projeto.
- **RF02:** Suportar 4 tipos nativos: `playbook`, `learning`, `reference` e `faq`.
- **RF03:** Compatibilidade nativa com Obsidian (YAML frontmatter, `#tags`, `[[wikilinks]]`, auto-descoberta de Vaults locais e pastas ignoradas).
- **RF04:** Resolução de contexto em cascata (`Projeto > KB montada > Global`).
- **RF05:** Briefing contextual compacto sob demanda (`get_project_briefing`).
- **RF06:** Busca contextual com filtros, expansão por `[[wikilinks]]` e backlinks.
- **RF07:** Exposição MCP completa (Tools, Resources, Prompts) em `stdio` e `Streamable HTTP` autenticado por KB.
- **RF08:** Detecção de duplicatas antes de gravar novos aprendizados/FAQs.
- **RF09:** Ciclo de vida (`draft → validated → canonical → deprecated` com `deprecated_reason` e `superseded_by`).
- **RF10:** Feedback loop (`report_outcome`: `helpful`, `outdated`, `failed`) impactando ranking e alertas de revisão.
- **RF11:** Promoção de aprendizados/FAQs para Playbook (`promote_to_playbook`) e propostas de atualização com diff (`propose_playbook_update`).
- **RF12:** Secret Scanner bloqueando credenciais + `.alexandriaignore` + `export`/`import` portável.

### Requisitos Não Funcionais
- **RNF01 — Latência:** consultas MCP locais `< 300ms (p95)`.
- **RNF02 — Token Budget:** respostas estruturadas com opção `summary` vs `full`.
- **RNF03 — Transporte Flexível:** `stdio` local zero-config e `Streamable HTTP` com Bearer Token por KB.
- **RNF04 — Lock-in Zero:** Markdown + YAML em disco como fonte de verdade; índice SQLite 100% reconstruível.
- **RNF05 — Segurança:** isolamento por KB/token e bloqueio automático de segredos.
- **RNF06 — Observabilidade:** telemetria de hits, taxa de resolução de buscas e lacunas (*zero-result queries*).

---

## 4. Épicos, Histórias e Status de Entrega do MVP

| Onda | Épico | Histórias Entregues | Status |
| :---: | :--- | :--- | :---: |
| **Onda 1** | **E1 (Fundação) + E2 Core + E5 CLI** | US1.1 (KBs e montagem), US1.2 (4 schemas), US1.3 (Parser Obsidian + Vault Manager), US1.4 (Secret Scanner + `.alexandriaignore`), US2.1–US2.3 (MCP `stdio`), US5.1 (CLI + `export`/`import`). | Concluído |
| **Onda 2** | **E3 (Contexto) + E4 (Anti-Entropia)** | US2.4 (Resources + Prompts), US3.2 (Ranqueamento contextual + `[[wikilinks]]` + backlinks), US3.3 (Deduplicação na captura), US4.1 (`report_outcome`), US4.2 (Ciclo de vida + `superseded_by`), US4.3 (`promote_to_playbook`). | Concluído |
| **Onda 3** | **E5 (Web Inbox & Telemetria) + E2 Remoto** | US2.5 (`Streamable HTTP` com tokens Bearer por KB), US5.2 (Web Inbox com Diff de propostas, Edição versionada, Aba Obsidian e módulo `apps/alexandria-web`), US5.3 (Painel de Telemetria, Top Hits e Lacunas). | Concluído |
| **Roadmap Futuro** | **Onda 2+ / Onda 4** | **Embeddings & Busca Híbrida (BM25 + Vetores)** sobre `EmbeddingProvider`; **Servidor Centralizado (`PostgreSQL + pgvector`) & Multi-usuário/RBAC** sobre `KnowledgeStore`; integrações **Ultron / Minerva**. | Planejado |
