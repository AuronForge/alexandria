# ADR-005: Busca Evolutiva (BM25 + Grafo de Links no MVP → Embeddings Plugáveis no Roadmap)

- **Status:** Aceita
- **Data:** 2026-12-26
- **Decisores:** Equipe Alexandria / AuronForge

## Contexto
Modelos de embeddings locais exigem download de pesos (~200MB–1GB) e dependências nativas (ONNX/PyTorch), enquanto embeddings via API exigem chave externa e enviam texto pessoal para nuvem. Para entregar valor imediato no MVP Local-First sem fricção de instalação, precisamos de uma estratégia incremental.

## Decisão
1. **MVP (Ondas 1–3):** utilizar **SQLite FTS5 (BM25)** combinado com:
   - ponderação contextual por escopo (`Projeto > KB montada > Global`), status (`canonical > validated > draft`) e feedback (`helpful` vs `failed`/`outdated`);
   - expansão de grafo via `[[wikilinks]]` e **Backlinks**;
   - deduplicação lexical (similaridade Jaccard) na captura.
2. **Evolução Futura (Onda 2+):** manter o contrato `EmbeddingProvider` em `storage/interfaces.py` pronto para plugar adaptadores locais (`fastembed`) ou API (Gemini/OpenAI), ativando busca híbrida (BM25 + Vetores com RRF) e chunking de documentos longos sem alterar o protocolo MCP nem os schemas.

## Consequências
- **Positivas:** instalação instantânea (zero dependências pesadas), privacidade total offline e resposta `< 300ms` para milhares de notas.
- **Trade-offs:** consultas puramente semânticas sem sobreposição lexical (sinônimos distantes) ganharão precisão significativa quando o `EmbeddingProvider` for ativado na próxima fase.
