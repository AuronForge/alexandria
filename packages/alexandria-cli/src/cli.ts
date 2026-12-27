#!/usr/bin/env node
import path from "node:path";
import { AlexandriaClient } from "../../alexandria-sdk/src/index.ts";
import type { DocumentStatus, KnowledgeBaseKind } from "../../alexandria-sdk/src/types.ts";
import {
  formatDoctorStatus,
  formatKindBadge,
  formatLifecycleBadge,
  renderAlexandriaBanner,
  type KnowledgeKind,
  type LifecycleStatus,
} from "./banner.ts";

function parseFlags(args: string[]): { positional: string[]; flags: Record<string, string | boolean> } {
  const positional: string[] = [];
  const flags: Record<string, string | boolean> = {};
  for (let i = 0; i < args.length; i++) {
    const token = args[i];
    if (token.startsWith("--")) {
      const key = token.slice(2);
      const next = args[i + 1];
      if (!next || next.startsWith("--")) {
        flags[key] = true;
      } else {
        flags[key] = next;
        i++;
      }
    } else {
      positional.push(token);
    }
  }
  return { positional, flags };
}

function printUsage(): void {
  console.log(renderAlexandriaBanner({ version: "1.0.0", transport: "stdio" }));
  console.log(`Uso:
  node packages/alexandria-cli/src/cli.ts <comando> [opções]

Comandos:
  init --workspace <dir>                               Inicializa workspace local e KBs padrão
  kb-list --workspace <dir>                            Lista Knowledge Bases registradas
  sync-obsidian --workspace <dir> --slug <id> --path <vault>
                                                       Registra e sincroniza um Vault do Obsidian
  search --workspace <dir> --query "<texto>" [--kb <slug>] [--project <id>]
                                                       Busca em playbooks, learnings, contexto e FAQs
  approve --workspace <dir> --id <docId> [--status validated|canonical|deprecated] [--reason "..."] [--superseded-by <id>]
                                                       Atualiza status de maturação de um documento
  export --workspace <dir> --output <arquivo.zip> [--kb <slug>]
                                                       Exporta KBs em pacote .zip portável
  import --workspace <dir> --input <arquivo.zip>       Importa pacote .zip de KBs para o workspace
  feedback --workspace <dir> --id <docId> --outcome helpful|failed|outdated [--note "<texto>"]
                                                       Registra eficácia de uso (loop anti-entropia)
  promote --workspace <dir> --sources <id1,id2> --title "<titulo>"
                                                       Promove aprendizados/FAQs para Playbook
  drafts --workspace <dir>                             Lista rascunhos pendentes na Inbox
  analytics --workspace <dir>                          Exibe telemetria, Top Hits e cobertura por KB
  token-create --workspace <dir> --name <nome> [--kbs playbooks,faqs] [--permissions read,write]
                                                       Gera token Bearer com escopo por KB (MCP HTTP)
  token-list --workspace <dir>                         Lista tokens MCP ativos
  token-revoke --workspace <dir> --id <tokenId>        Revoga um token MCP
  doctor --workspace <dir>                             Diagnostica saúde, links quebrados e lacunas
`);
}

function main(): void {
  const [, , command, ...rest] = process.argv;
  if (!command || command === "--help" || command === "-h") {
    printUsage();
    return;
  }

  const { flags } = parseFlags(rest);
  const workspaceDir = String(flags.workspace ?? path.resolve(process.cwd(), ".alexandria-workspace"));
  const client = new AlexandriaClient({ workspaceDir });

  switch (command) {
    case "init": {
      const res = client.initWorkspace();
      console.log(renderAlexandriaBanner({ version: "1.0.0", transport: "stdio", workspace: workspaceDir }));
      console.log(JSON.stringify(res, null, 2));
      break;
    }
    case "kb-list": {
      const res = client.listKnowledgeBases();
      console.log(JSON.stringify(res, null, 2));
      break;
    }
    case "sync-obsidian": {
      const slug = String(flags.slug ?? "obsidian");
      const vaultPath = String(flags.path ?? "");
      if (!vaultPath) {
        throw new Error("Informe --path <caminho-do-vault-obsidian>");
      }
      client.registerKnowledgeBase({
        slug,
        name: String(flags.name ?? `Obsidian (${slug})`),
        path: path.resolve(vaultPath),
        kind: (flags.kind as KnowledgeBaseKind) ?? "obsidian",
        readOnly: true,
      });
      const res = client.sync(slug);
      console.log(JSON.stringify(res, null, 2));
      break;
    }
    case "search": {
      const query = String(flags.query ?? "");
      if (!query) throw new Error("Informe --query \"<termo>\"");
      const res = client.search(query, {
        kb: flags.kb ? String(flags.kb) : undefined,
        project: flags.project ? String(flags.project) : undefined,
        type: flags.type ? String(flags.type) : undefined,
      });
      if (flags.json) {
        console.log(JSON.stringify(res, null, 2));
        break;
      }
      for (const hit of res.results) {
        const kindBadge = formatKindBadge(hit.type as KnowledgeKind);
        const statusBadge = formatLifecycleBadge(hit.status as LifecycleStatus);
        console.log(`${kindBadge} ${statusBadge}  ${hit.title} (kb://${hit.kb})`);
      }
      if (res.count === 0) {
        console.log(formatDoctorStatus("Nenhum resultado encontrado", "warn", `query="${query}" registrada como lacuna`));
      }
      break;
    }
    case "approve": {
      const id = String(flags.id ?? "");
      if (!id) throw new Error("Informe --id <docId>");
      const status = (flags.status ? String(flags.status) : "validated") as DocumentStatus;
      const res = client.setStatus(id, status, {
        reason: flags.reason ? String(flags.reason) : undefined,
        supersededBy: flags["superseded-by"] ? String(flags["superseded-by"]) : undefined,
      });
      console.log(JSON.stringify(res, null, 2));
      break;
    }
    case "export": {
      const output = String(flags.output ?? "");
      if (!output) throw new Error("Informe --output <caminho.zip>");
      console.log(JSON.stringify(client.exportBundle(output, flags.kb ? String(flags.kb) : undefined), null, 2));
      break;
    }
    case "import": {
      const input = String(flags.input ?? "");
      if (!input) throw new Error("Informe --input <caminho.zip>");
      console.log(JSON.stringify(client.importBundle(input), null, 2));
      break;
    }
    case "feedback": {
      const id = String(flags.id ?? "");
      const outcome = String(flags.outcome ?? "") as "helpful" | "failed" | "outdated";
      if (!id || !outcome) throw new Error("Informe --id <docId> e --outcome helpful|failed|outdated");
      const res = client.reportOutcome(id, outcome, flags.note ? String(flags.note) : undefined);
      console.log(JSON.stringify(res, null, 2));
      break;
    }
    case "promote": {
      const sources = String(flags.sources ?? "").split(",").map((s) => s.trim()).filter(Boolean);
      const title = String(flags.title ?? "");
      if (!sources.length || !title) throw new Error("Informe --sources <id1,id2> e --title \"<titulo>\"");
      const res = client.promoteToPlaybook(sources, title, flags.kb ? String(flags.kb) : "playbooks");
      console.log(JSON.stringify(res, null, 2));
      break;
    }
    case "drafts": {
      const res = client.listDrafts();
      for (const d of res.drafts) {
        console.log(`${formatKindBadge(d.type as KnowledgeKind)} ${formatLifecycleBadge(d.status as LifecycleStatus)}  ${d.title} (${d.id})`);
      }
      if (res.drafts.length === 0) {
        console.log(formatDoctorStatus("Inbox vazia", "ok", "nenhum draft pendente de curadoria"));
      }
      break;
    }
    case "analytics": {
      console.log(JSON.stringify(client.analytics(), null, 2));
      break;
    }
    case "token-create": {
      const name = String(flags.name ?? "");
      if (!name) throw new Error("Informe --name <nome-do-token>");
      const kbs = String(flags.kbs ?? "*").split(",").map((s) => s.trim()).filter(Boolean);
      const perms = String(flags.permissions ?? "read,write").split(",").map((s) => s.trim()).filter(Boolean);
      console.log(JSON.stringify(client.createToken(name, kbs, perms), null, 2));
      break;
    }
    case "token-list": {
      console.log(JSON.stringify(client.listTokens(), null, 2));
      break;
    }
    case "token-revoke": {
      const id = String(flags.id ?? "");
      if (!id) throw new Error("Informe --id <tokenId>");
      console.log(JSON.stringify(client.revokeToken(id), null, 2));
      break;
    }
    case "doctor": {
      const res = client.doctor() as {
        healthy: boolean;
        totalKnowledgeBases: number;
        totalDocuments: number;
        draftDocuments: number;
        brokenWikilinks: unknown[];
        recentZeroResultQueries: unknown[];
      };
      console.log(renderAlexandriaBanner({ version: "1.0.0", transport: "stdio", workspace: workspaceDir, docsIndexed: res.totalDocuments }));
      console.log(formatDoctorStatus("Workspace", res.healthy ? "ok" : "blocked", `${res.totalKnowledgeBases} KBs, ${res.totalDocuments} docs`));
      console.log(formatDoctorStatus("Inbox de Curadoria", res.draftDocuments > 0 ? "warn" : "ok", `${res.draftDocuments} drafts pendentes`));
      console.log(formatDoctorStatus("Wikilinks Quebrados", res.brokenWikilinks.length > 0 ? "warn" : "ok", `${res.brokenWikilinks.length} detectados`));
      console.log(formatDoctorStatus("Lacunas (Zero-Result)", res.recentZeroResultQueries.length > 0 ? "warn" : "ok", `${res.recentZeroResultQueries.length} recentes`));
      break;
    }
    default:
      printUsage();
      process.exitCode = 1;
  }
}

try {
  main();
} catch (err) {
  console.error(`[alexandria] erro: ${(err as Error).message}`);
  process.exitCode = 1;
}
