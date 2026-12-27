# ADR-001: Persistência Local-First (Markdown + SQLite FTS5) com Backend Plugável para PostgreSQL

- **Status:** Aceita
- **Data:** 2026-12-26
- **Decisores:** Equipe Alexandria / AuronForge

## Contexto
A Alexandria inicia com foco em **uso individual** (projetos pessoais, playbooks, FAQs e integração direta com vaults do Obsidian), mas tem no roadmap a evolução para **uso em time** via servidor centralizado. Precisávamos escolher o modelo de persistência sem criar lock-in nem exigir Docker/banco externo para rodar no dia a dia.

## Decisão
Adotar **Local-First** no MVP:
1. **Arquivos Markdown + YAML frontmatter** são a única fonte de verdade (100% versionáveis no Git e abríveis diretamente no Obsidian).
2. **SQLite + FTS5** (`.alexandria/index.db`) atua exclusivamente como índice local reconstruível para busca BM25, grafo de `[[wikilinks]]`, feedback e telemetria.
3. Todo o acesso a dados fica atrás da interface abstrata `KnowledgeStore` (`services/alexandria-core/src/alexandria_core/storage/interfaces.py`), permitindo plugar um `PostgresStorageBackend` (**PostgreSQL + pgvector**) na Onda 4 sem reescrever regras de negócio.

## Consequências
- **Positivas:** zero infraestrutura local, latência `< 300ms`, funcionamento 100% offline, interoperabilidade imediata com Obsidian e lock-in zero.
- **Trade-offs:** concorrência multi-usuário simultânea fica delegada à futura implementação PostgreSQL (Onda 4).
- **Lição operacional (Windows):** conexões SQLite devem ser fechadas explicitamente em `@contextmanager` (`finally: conn.close()`) para evitar `WinError 32`.
