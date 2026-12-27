# Guia de Contribuição — Semantic Commit & Semantic Versioning

A **Alexandria *by AuronForge*** adota **Conventional Commits (Semantic Commit)** e **Semantic Versioning (SemVer)** como padrão obrigatório em todas as branches.

---

## 1. Semantic Commit (Conventional Commits)

### Formato
```text
<type>(<scope opcional>): <descrição curta no imperativo>

[corpo opcional]

[rodapé opcional: BREAKING CHANGE: ...]
```

### Tipos Permitidos
| Tipo | Quando usar | Impacto SemVer |
| :--- | :--- | :---: |
| `feat` | Nova funcionalidade para o usuário, MCP, CLI, SDK ou Web UI | `MINOR` (`0.X.0`) |
| `fix` | Correção de bug | `PATCH` (`0.0.X`) |
| `feat!` / `BREAKING CHANGE` | Mudança incompatível em contrato, schema, MCP Tool ou API | `MAJOR` (`X.0.0`) |
| `docs` | Alterações apenas em documentação (`README`, `docs/`, `CHANGELOG`, ADRs) | — |
| `refactor` | Refatoração de código sem alterar comportamento externo | — |
| `perf` | Melhoria de performance (ex.: busca, indexação) | `PATCH` |
| `test` | Adição ou ajuste de testes automatizados | — |
| `chore` | Tarefas de manutenção, release, bump de versão, dependências | — |
| `ci` | Workflows de CI/CD | — |
| `style` | Formatação, lint ou ajustes puramente estéticos sem impacto lógico | — |

### Escopos Comuns na Alexandria
`core`, `mcp`, `obsidian`, `auth`, `ui`, `cli`, `sdk`, `web`, `contracts`, `docs`, `release`

### Exemplos Válidos
- `feat(obsidian): add file watcher for automatic vault re-indexing`
- `fix(ui): resolve modal backdrop focus trap on Escape`
- `docs(adrs): add ADR-006 for fastembed local embeddings`
- `feat(mcp)!: rename search_knowledge response field summary to excerpt`

### Ativar o Hook Local de Validação
O hook já fica versionado em `.githooks/commit-msg`. Para ativá-lo em qualquer clone novo:
```bash
git config core.hooksPath .githooks
```

---

## 2. Semantic Versioning (SemVer — `MAJOR.MINOR.PATCH`)

- **`MAJOR` (`v2.0.0`):** mudanças incompatíveis em contratos JSON (`contracts/`), protocolo MCP ou API pública.
- **`MINOR` (`v1.1.0`):** novas funcionalidades retrocompatíveis (ex.: File Watcher Obsidian, Embeddings plugáveis).
- **`PATCH` (`v1.0.1`):** correções de bugs e ajustes internos retrocompatíveis.

### Fluxo de Release (`develop` → `main`)
1. Desenvolver e commitar na branch `develop` usando Semantic Commits.
2. Atualizar `CHANGELOG.md` (mover itens de `[Unreleased]` para `[X.Y.Z]`) e atualizar a versão nos manifests (`pyproject.toml`, `__init__.py`, `package.json`, `banner.ts`/`cli.ts`).
3. Rodar toda a suíte de testes (Python + TypeScript).
4. Mergear `develop` → `main` (`git merge --no-ff develop`), criar tag anotada `vX.Y.Z` e sincronizar `develop` com `main`.
