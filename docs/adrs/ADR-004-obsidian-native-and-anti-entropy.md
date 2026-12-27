# ADR-004: Padrão Obsidian-Native e Ciclo Anti-Entropia

- **Status:** Aceita
- **Data:** 2026-12-27
- **Decisores:** Equipe Alexandria / AuronForge

## Contexto
Usuários de Second Brain já mantêm notas valiosas no **Obsidian** (`[[wikilinks]]`, `#tags`, YAML frontmatter). Ao mesmo tempo, permitir que agentes de IA gravem aprendizados automaticamente traz o risco de poluir a base com duplicatas, credenciais ou informações obsoletas.

## Decisão
1. **Obsidian-Native:** ler e gerar Markdown 100% compatível com Obsidian, extraindo `[[wikilinks]]` (com cálculo de **Backlinks** e detecção de links quebrados), suportando auto-descoberta de Vaults locais (`obsidian.json`), modo `readOnly` por padrão, `ignoreFolders`, `.alexandriaignore` e subpasta isolada `inboxFolder` (`_alexandria-inbox`) quando escrita estiver habilitada.
2. **Ciclo Anti-Entropia:**
   - Capturas de agentes sempre entram como `draft` (ou como **proposta de diff** em `propose_playbook_update` para playbooks existentes).
   - Maturação explícita: `draft → validated → canonical → deprecated` (com `deprecated_reason` e `superseded_by`).
   - Feedback de uso (`report_outcome`: `helpful`, `outdated`, `failed`) ajusta o ranking e sinaliza itens para revisão.
   - **Secret Scanner** bloqueia gravação e indexação de tokens/senhas antes de tocar disco ou SQLite.

## Consequências
- **Positivas:** o usuário pode continuar editando seu Second Brain no Obsidian normalmente enquanto a Alexandria mantém qualidade, segurança e contexto confiável para as IAs.
- **Trade-offs:** exige um passo leve de curadoria humana na Inbox para promover `drafts` e aprovar propostas de diff.
