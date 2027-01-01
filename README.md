<p align="left">
  <img src="./brand/logos/alexandria-horizontal-dark.svg" alt="Alexandria by AuronForge" height="72" />
</p>

# Alexandria *by AuronForge*

> **Conhecimento preservado. Luz para cada decisão.**  
> Módulo de Memória, Playbooks e Bases de Contexto do **AuronForge AI Hub** (ao lado de **Ultron** e **Minerva**).

**Alexandria** é uma plataforma **MCP-First**, **Local-First** e **Obsidian-Native** de Playbooks, Knowledge Bases (Bases de Contexto para IAs), Memória de Aprendizados e Dúvidas de Usuários (FAQ/Q&A).

## Documentação Completa

- [Índice da Documentação](./docs/README.md)
- [Discovery, MVP e Mapa de Priorização](./docs/discovery.md)
- [Roadmap de Produto & Evolução Técnica](./docs/roadmap.md)
- [Arquitetura da Solução](./docs/solution-architecture.md)
- [Guia Rápido — Rodar Localmente](./docs/local-setup.md)
- [Guia de Uso Completo (Web, Obsidian, CLI, SDK, MCP)](./docs/usage-guide.md)
- [ADRs — Registros de Decisão Arquitetural](./docs/adrs/)

## Topologia Modular (Multi-Repo Ready)

Cada diretório abaixo é um módulo independente com seu próprio manifest, testes e contrato de interface, pronto para extração em repositório separado caso necessário:

| Módulo | Linguagem | Responsabilidade |
| :--- | :---: | :--- |
| `contracts/` | JSON Schema | Contratos canônicos compartilhados (KB, Documentos, Configuração de Projeto). |
| `services/alexandria-core/` | Python 3.11+ | Domínio, Storage Local-First (Markdown + SQLite FTS5), Parser Obsidian, Secret Scanner, Busca e **Servidor MCP (`stdio`)**. |
| `packages/alexandria-sdk/` | TypeScript | SDK tipado para consumir a Alexandria a partir de aplicações Node.js/TypeScript. |
| `packages/alexandria-cli/` | TypeScript | CLI `alexandria` (`init`, `kb`, `sync-obsidian`, `search`, `approve`, `doctor`). |
| `apps/alexandria-web/` | TypeScript | *(Reservado — Onda 3)* Web Inbox de curadoria e painel de saúde/lacunas. |

## Início Rápido (Onda 1)

### 1. Inicializar um workspace local
```bash
node packages/alexandria-cli/src/cli.ts init --workspace ./meu-segundo-cerebro
```

### 2. Conectar o Servidor MCP (`stdio`) na sua IDE / Agente
```json
{
  "mcpServers": {
    "alexandria": {
      "command": "python",
      "args": [
        "-m",
        "alexandria_core.mcp_server",
        "--workspace",
        "./meu-segundo-cerebro"
      ],
      "env": {
        "PYTHONPATH": "./services/alexandria-core/src"
      }
    }
  }
}
```

### 3. Executar Testes
- **Core Python + MCP:**
  ```bash
  PYTHONPATH=services/alexandria-core/src python -m unittest discover -s services/alexandria-core/tests -v
  ```
- **SDK e CLI TypeScript (Node 22+):**
  ```bash
  node --test packages/alexandria-sdk/tests/client.test.ts
  ```

## Roadmap Técnico
- **Onda 1 (Atual):** Local-First (Markdown + SQLite FTS5), Obsidian Parser (`[[wikilinks]]`), Secret Scanner, MCP `stdio`, SDK & CLI TS.
- **Onda 2 (Futuro):** Embeddings plugáveis (Local/API), Busca Híbrida (BM25 + Vetores), Deduplicação Semântica e Ciclo Anti-Entropia.
- **Onda 3 (Futuro):** Web Inbox (`apps/alexandria-web`) e Transporte MCP `Streamable HTTP`.
- **Onda 4 (Futuro):** Servidor Centralizado (`PostgreSQL + pgvector`) e multi-usuário/RBAC.
