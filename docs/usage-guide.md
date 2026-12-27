# Guia de Uso — Alexandria *by AuronForge*

Este guia cobre todas as formas de operar a **Alexandria**: Interface Web, Integração com Obsidian, Servidor MCP (`stdio` e `Streamable HTTP`), CLI e SDK TypeScript.

---

## 1. Pré-requisitos
- **Python 3.11+** (testado em Python 3.13 — zero dependências obrigatórias para o MVP)
- **Node.js 22+** (para a CLI, o SDK TypeScript e `apps/alexandria-web`)

---

## 2. Interface Web & Servidor HTTP Local

### Subir o servidor local
```bash
python services/alexandria-core/run_http.py \
  --workspace ./meu-segundo-cerebro \
  --host 127.0.0.1 \
  --port 8787 \
  --seed-demo
```

Acesse **http://127.0.0.1:8787**. Use `--require-auth` se quiser exigir `Authorization: Bearer <token>` em todas as chamadas `POST /mcp`.

### Abas da Web UI
1. **Explorar:** filtre por Knowledge Base ou tipo (`playbook`, `learning`, `reference`, `faq`), busque termos, navegue por `[[wikilinks]]` e **Backlinks**, edite documentos, envie feedback (`👍 Útil`, `⚠ Desatualizado`, `✕ Falhou`), promova aprendizados para Playbook (`→ Playbook`) ou gerencie status (`Validar`, `Tornar Canônico`, `Depreciar` com motivo e `superseded_by`).
2. **Inbox:** revise e aprove/rejeite **Propostas de Atualização de Playbooks** (com diff colorido) e **Drafts** capturados por agentes de IA.
3. **Obsidian:** detecte automaticamente seus Vaults locais, inspecione a pasta antes de conectar, configure modo (**Somente Leitura** ou **Leitura & Escrita** com subpasta `_alexandria-inbox`), defina pastas ignoradas e sincronize/desconecte sem risco.
4. **+ Novo Registro:** cadastre aprendizados, playbooks, FAQs ou notas de contexto com proteção ativa de **Secret Scanner** e **Detecção de Duplicatas**.
5. **MCP & Tokens:** gere/revogue tokens Bearer restritos por KB (`allowedKbs`) e teste chamadas JSON-RPC 2.0 ao vivo.
6. **Telemetria & Saúde:** acompanhe **Taxa de Resolução de Buscas**, **Top Hits**, **Itens Sinalizados para Revisão**, **Wikilinks Quebrados** e **Buscas Sem Resultado** (com botão *Criar FAQ a partir desta dúvida*).

---

## 3. Conectando seu Vault do Obsidian

### Pela Web UI (Recomendado)
1. Abra a aba **Obsidian** em http://127.0.0.1:8787.
2. Clique em **Selecionar** em um dos Vaults detectados automaticamente (ou informe o caminho manual da pasta) e clique em **Inspecionar Pasta**.
3. Escolha o modo:
   - **Somente Leitura:** ideal para indexar seu Second Brain sem que nenhuma IA modifique seus arquivos.
   - **Leitura & Escrita:** permite que agentes salvem rascunhos isolados dentro de `_alexandria-inbox/`.
4. Ajuste as pastas ignoradas (ex.: `.obsidian, .trash, .git, templates`) e clique em **Salvar & Sincronizar Vault**.

### Pela CLI
```bash
node --experimental-strip-types packages/alexandria-cli/src/cli.ts sync-obsidian \
  --workspace ./meu-segundo-cerebro \
  --slug obsidian-pessoal \
  --path "C:/Users/seu-usuario/Documents/MeuVault"
```

---

## 4. Conectando a Alexandria via MCP

### 4.1 Transporte `stdio` (Antigravity, Claude Desktop, Cursor, VS Code)
Adicione ao seu `mcp_config.json`:
```json
{
  "mcpServers": {
    "alexandria": {
      "command": "python",
      "args": [
        "C:\\Users\\dudu_\\.gemini\\antigravity\\scratch\\alexandria\\services\\alexandria-core\\run_mcp.py"
      ],
      "env": {
        "ALEXANDRIA_WORKSPACE": "C:\\Users\\dudu_\\.alexandria",
        "PYTHONIOENCODING": "utf-8"
      }
    }
  }
}
```

### 4.2 Transporte `Streamable HTTP` (Remoto / Escopo por KB)
1. Gere um token na aba **MCP & Tokens** ou via CLI:
   ```bash
   node --experimental-strip-types packages/alexandria-cli/src/cli.ts token-create \
     --workspace ./meu-segundo-cerebro \
     --name "Agente Suporte" \
     --kbs playbooks,faqs \
     --permissions read
   ```
2. Envie requisições JSON-RPC 2.0 para `POST http://127.0.0.1:8787/mcp` com o header:
   ```http
   Authorization: Bearer alx_...
   Content-Type: application/json
   ```

### 4.3 Catálogo MCP Disponível
- **12 Tools:** `list_knowledge_bases`, `search_knowledge`, `get_playbook`, `get_project_briefing`, `answer_faq`, `record_learning`, `record_faq`, `save_reference_note`, `report_outcome`, `promote_to_playbook`, `propose_playbook_update`, `sync_knowledge_bases`.
- **Resources:** `kb://{slug}`, `playbook://{id}`, `memory://{id}`, `faq://{id}`, `project://{id}/briefing`.
- **Prompts:** `start-task-with-context`, `capture-retrospective`, `answer-user-question`.

---

## 5. Referência Rápida da CLI (`alexandria-cli`)

```bash
# Inicializar workspace
node --experimental-strip-types packages/alexandria-cli/src/cli.ts init --workspace ./ws

# Buscar conhecimento
node --experimental-strip-types packages/alexandria-cli/src/cli.ts search --workspace ./ws --query "sqlite"

# Listar rascunhos da Inbox
node --experimental-strip-types packages/alexandria-cli/src/cli.ts drafts --workspace ./ws

# Aprovar ou depreciar com motivo e substituto
node --experimental-strip-types packages/alexandria-cli/src/cli.ts approve --workspace ./ws --id playbooks/guia --status canonical
node --experimental-strip-types packages/alexandria-cli/src/cli.ts approve --workspace ./ws --id playbooks/antigo --status deprecated --reason "Substituído" --superseded-by playbooks/novo

# Registrar feedback e promover aprendizado para Playbook
node --experimental-strip-types packages/alexandria-cli/src/cli.ts feedback --workspace ./ws --id learnings/erro-x --outcome helpful
node --experimental-strip-types packages/alexandria-cli/src/cli.ts promote --workspace ./ws --sources learnings/erro-x --title "Playbook Erro X"

# Exportar e importar pacotes portáveis (.zip)
node --experimental-strip-types packages/alexandria-cli/src/cli.ts export --workspace ./ws --output ./backup-alexandria.zip
node --experimental-strip-types packages/alexandria-cli/src/cli.ts import --workspace ./novo-ws --input ./backup-alexandria.zip

# Telemetria e diagnóstico
node --experimental-strip-types packages/alexandria-cli/src/cli.ts analytics --workspace ./ws
node --experimental-strip-types packages/alexandria-cli/src/cli.ts doctor --workspace ./ws
```

---

## 6. Usando `.alexandriaignore`
Crie um arquivo `.alexandriaignore` na raiz do workspace ou dentro de uma Knowledge Base para excluir arquivos sensíveis ou temporários da indexação e exportação:
```gitignore
# Exemplo de .alexandriaignore
*.secret.md
privado/*
rascunhos/*.md
```

---

## 7. Uso Programático via SDK TypeScript (`@alexandria/sdk`)
```ts
import { AlexandriaClient } from "./packages/alexandria-sdk/src/index.ts";

const client = new AlexandriaClient({ workspaceDir: "./meu-segundo-cerebro" });
client.initWorkspace();
const hits = client.search("obsidian", { kb: "faqs" });
console.log(hits.results);
```
