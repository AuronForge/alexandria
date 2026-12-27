# ADR-002: Arquitetura MCP-First (`stdio` + `Streamable HTTP` com Tokens Bearer por KB)

- **Status:** Aceita
- **Data:** 2026-12-26
- **Decisores:** Equipe Alexandria / AuronForge

## Contexto
Wikis tradicionais morrem porque dependem de disciplina manual para consultar e atualizar conhecimento. Como a Alexandria existe para apoiar desenvolvedores e agentes de IA (Antigravity, IDEs, Ultron), o protocolo de acesso dos agentes precisa ser cidadão de primeira classe desde o dia 1.

## Decisão
1. Construir a Alexandria como um **Servidor MCP (Model Context Protocol)** nativo em JSON-RPC 2.0 (sem dependências externas obrigatórias no runtime), expondo **Tools**, **Resources** (`kb://`, `playbook://`, `memory://`, `faq://`, `project://{id}/briefing`) e **Prompts**.
2. Suportar dois transportes:
   - **`stdio` (`run_mcp.py`):** para uso local imediato em IDEs e CLIs com zero configuração de rede.
   - **`Streamable HTTP` (`POST /mcp` com `Mcp-Session-Id`):** para acesso remoto e compartilhado, protegido por **Tokens Bearer (`alx_...`)** armazenados como hash SHA-256 com escopo granular por `allowedKbs` e `permissions` (`read`/`write`).
3. Otimizar respostas das tools para baixo consumo de tokens (`detail: "summary" | "full"`).

## Consequências
- **Positivas:** conhecimento ativo no fluxo de trabalho das IAs; isolamento seguro de KBs privadas (ex.: Obsidian pessoal) quando expondo KBs públicas/de projeto a outros agentes.
- **Trade-offs:** requer cuidado com encoding `UTF-8` explícito em pipes `stdio` no Windows (`sys.stdin/stdout.reconfigure(encoding="utf-8")`).
