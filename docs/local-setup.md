# Guia Rápido — Como Rodar a Alexandria Localmente

Guia direto para subir a **Alexandria *by AuronForge*** na sua máquina (Web UI, API HTTP, Servidor MCP `stdio` / `Streamable HTTP`, CLI e Testes).

---

## 1. Pré-requisitos
- **Python 3.11+** (zero dependências externas obrigatórias no core)
- **Node.js 22+** (para CLI, SDK TypeScript e gateway `apps/alexandria-web`)

Entre na raiz do repositório:
```powershell
cd D:\workspace\git\projetos-auronforge\auronforge-ai-hub\alexandria
```

---

## 2. Subir a Web UI + API HTTP + MCP `Streamable HTTP` (porta `4303`)

```powershell
python services/alexandria-core/run_http.py --workspace .\.alexandria-workspace --host 127.0.0.1 --port 4303 --seed-demo
```

- **Web UI:** http://127.0.0.1:4303 (ou http://localhost:4303)
- **Endpoint MCP Streamable HTTP:** `http://127.0.0.1:4303/mcp`
- *(Para exigir autenticação Bearer em `/mcp` ao compartilhar com colegas na rede/túnel, adicione `--require-auth` e `--host 0.0.0.0`.)*

---

## 3. *(Opcional)* Subir o Gateway Web Desacoplado (`apps/alexandria-web`, porta `3087`)

```powershell
$env:ALEXANDRIA_CORE_URL = "http://127.0.0.1:4303"
$env:PORT = "3087"
node --experimental-strip-types apps/alexandria-web/src/server.ts
```

---

## 4. Rodar o Servidor MCP `stdio` (Antigravity, Codex, Claude CLI, Gemini CLI)

```powershell
$env:ALEXANDRIA_WORKSPACE = "D:\workspace\git\projetos-auronforge\auronforge-ai-hub\alexandria\.alexandria-workspace"
python services/alexandria-core/run_mcp.py
```

### Exemplo de configuração `mcp_config.json` (`stdio`)
```json
{
  "mcpServers": {
    "alexandria": {
      "command": "python",
      "args": [
        "D:\\workspace\\git\\projetos-auronforge\\auronforge-ai-hub\\alexandria\\services\\alexandria-core\\run_mcp.py"
      ],
      "env": {
        "ALEXANDRIA_WORKSPACE": "D:\\workspace\\git\\projetos-auronforge\\auronforge-ai-hub\\alexandria\\.alexandria-workspace",
        "PYTHONIOENCODING": "utf-8"
      }
    }
  }
}
```

---

## 5. Comandos Principais da CLI (`alexandria-cli`)

```powershell
# Ajuda completa
node --experimental-strip-types packages/alexandria-cli/src/cli.ts --help

# Inicializar workspace local
node --experimental-strip-types packages/alexandria-cli/src/cli.ts init --workspace .\.alexandria-workspace

# Sincronizar um Vault do Obsidian
node --experimental-strip-types packages/alexandria-cli/src/cli.ts sync-obsidian --workspace .\.alexandria-workspace --slug obsidian-pessoal --path "C:\Users\seu-usuario\Documents\MeuVault"

# Buscar conhecimento
node --experimental-strip-types packages/alexandria-cli/src/cli.ts search --workspace .\.alexandria-workspace --query "alexandria"

# Diagnóstico de saúde e lacunas
node --experimental-strip-types packages/alexandria-cli/src/cli.ts doctor --workspace .\.alexandria-workspace

# Exportar / importar pacote portável (.zip)
node --experimental-strip-types packages/alexandria-cli/src/cli.ts export --workspace .\.alexandria-workspace --output .\backup-alexandria.zip
node --experimental-strip-types packages/alexandria-cli/src/cli.ts import --workspace .\novo-ws --input .\backup-alexandria.zip
```

---

## 6. Rodar os Testes Automatizados

```powershell
# Core Python + MCP + Obsidian + Auth + Espaços de Projetos (11 testes)
$env:PYTHONPATH = "D:\workspace\git\projetos-auronforge\auronforge-ai-hub\alexandria\services\alexandria-core\src"
python -m unittest discover -s services/alexandria-core/tests -v

# SDK TypeScript (integração com Core Python)
node --experimental-strip-types --test packages/alexandria-sdk/tests/client.test.ts
```

---

## 7. Ativar o Hook de Semantic Commit (Clone Novo)

```powershell
git config core.hooksPath .githooks
```
