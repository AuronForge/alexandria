# ADR-003: Monorepo Poliglota (Python Core + TypeScript SDK/CLI/Web) Preparado para Multi-Repo

- **Status:** Aceita
- **Data:** 2026-12-26
- **Decisores:** Equipe Alexandria / AuronForge

## Contexto
O ecossistema de IA/RAG/Embeddings é mais maduro em **Python**, enquanto a experiência de CLI, SDK para apps web e Web UI é mais produtiva em **TypeScript (Node.js)**. Além disso, os módulos podem precisar evoluir em repositórios separados no futuro.

## Decisão
1. Estruturar o repositório como **monorepo poliglota com fronteiras estritas**:
   - `contracts/` — JSON Schemas canônicos.
   - `services/alexandria-core/` (Python) — **dono único do domínio**, persistência, parser Obsidian, Secret Scanner, busca e servidor MCP.
   - `packages/alexandria-sdk/` (TypeScript) — cliente tipado consumindo o core via bridge JSON.
   - `packages/alexandria-cli/` (TypeScript) — CLI administrativa com banner ANSI oficial.
   - `apps/alexandria-web/` (TypeScript) — gateway/BFF web desacoplado.
2. **Regra de Ouro:** nenhuma regra de negócio é duplicada entre Python e TypeScript. Toda comunicação entre linguagens ocorre via contratos JSON ou HTTP/MCP.

## Consequências
- **Positivas:** cada pasta possui manifest próprio (`pyproject.toml` ou `package.json`) e testes isolados, podendo ser extraída para um repositório Git independente sem refatoração arquitetural.
- **Trade-offs:** exige Python 3.11+ e Node.js 22+ instalados no ambiente de desenvolvimento.
