import { spawnSync } from "node:child_process";
import path from "node:path";
import { fileURLToPath } from "node:url";
import type { AlexandriaClientOptions, DocumentStatus, KnowledgeBase, SearchHit } from "./types.ts";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const DEFAULT_CORE_SRC = path.resolve(__dirname, "../../../services/alexandria-core/src");

export class AlexandriaClient {
  private readonly workspaceDir: string;
  private readonly pythonBin: string;
  private readonly coreSrcDir: string;

  constructor(options: AlexandriaClientOptions) {
    this.workspaceDir = path.resolve(options.workspaceDir);
    this.pythonBin = options.pythonBin ?? "python";
    this.coreSrcDir = options.coreSrcDir ? path.resolve(options.coreSrcDir) : DEFAULT_CORE_SRC;
  }

  private execBridge<T>(args: string[]): T {
    const existingPyPath = process.env.PYTHONPATH ? `${path.delimiter}${process.env.PYTHONPATH}` : "";
    const result = spawnSync(
      this.pythonBin,
      ["-m", "alexandria_core.bridge", "--workspace", this.workspaceDir, ...args],
      {
        encoding: "utf-8",
        env: {
          ...process.env,
          PYTHONPATH: `${this.coreSrcDir}${existingPyPath}`,
        },
      }
    );

    if (result.error) {
      throw new Error(`Falha ao invocar alexandria-core (${this.pythonBin}): ${result.error.message}`);
    }

    const stdout = (result.stdout ?? "").trim();
    if (!stdout) {
      throw new Error(`alexandria-core retornou saída vazia. stderr: ${result.stderr}`);
    }

    const parsed = JSON.parse(stdout) as { ok: boolean; data?: T; error?: string };
    if (!parsed.ok) {
      throw new Error(parsed.error ?? "Erro desconhecido no alexandria-core");
    }
    return parsed.data as T;
  }

  initWorkspace(): Record<string, unknown> {
    return this.execBridge(["init"]);
  }

  listKnowledgeBases(): { knowledgeBases: KnowledgeBase[] } {
    return this.execBridge(["kb-list"]);
  }

  registerKnowledgeBase(kb: KnowledgeBase): { knowledgeBase: KnowledgeBase } {
    const args = [
      "kb-register",
      "--slug",
      kb.slug,
      "--name",
      kb.name,
      "--path",
      kb.path,
      "--kind",
      kb.kind,
    ];
    if (kb.description) args.push("--description", kb.description);
    if (kb.readOnly) args.push("--read-only");
    return this.execBridge(args);
  }

  mountProject(projectId: string, kbs: string[], name?: string): Record<string, unknown> {
    const args = ["project-mount", "--project", projectId, "--kbs", kbs.join(",")];
    if (name) args.push("--name", name);
    return this.execBridge(args);
  }

  sync(kbSlug?: string): Record<string, unknown> {
    const args = ["sync"];
    if (kbSlug) args.push("--kb", kbSlug);
    return this.execBridge(args);
  }

  search(query: string, opts?: { kb?: string; project?: string; type?: string; limit?: number }): { count: number; results: SearchHit[] } {
    const args = ["search", "--query", query];
    if (opts?.kb) args.push("--kb", opts.kb);
    if (opts?.project) args.push("--project", opts.project);
    if (opts?.type) args.push("--type", opts.type);
    if (opts?.limit) args.push("--limit", String(opts.limit));
    return this.execBridge(args);
  }

  setStatus(
    docId: string,
    status: DocumentStatus,
    opts?: { reason?: string; supersededBy?: string }
  ): Record<string, unknown> {
    const args = ["set-status", "--id", docId, "--status", status];
    if (opts?.reason) args.push("--reason", opts.reason);
    if (opts?.supersededBy) args.push("--superseded-by", opts.supersededBy);
    return this.execBridge(args);
  }

  exportBundle(outputZip: string, kbSlug?: string): Record<string, unknown> {
    const args = ["export", "--output", outputZip];
    if (kbSlug) args.push("--kb", kbSlug);
    return this.execBridge(args);
  }

  importBundle(inputZip: string): Record<string, unknown> {
    return this.execBridge(["import", "--input", inputZip]);
  }

  reportOutcome(docId: string, outcome: "helpful" | "failed" | "outdated", note?: string): Record<string, unknown> {
    const args = ["feedback", "--id", docId, "--outcome", outcome];
    if (note) args.push("--note", note);
    return this.execBridge(args);
  }

  promoteToPlaybook(sourceIds: string[], title: string, kb = "playbooks"): Record<string, unknown> {
    return this.execBridge(["promote", "--sources", sourceIds.join(","), "--title", title, "--kb", kb]);
  }

  listDrafts(): { drafts: SearchHit[] } {
    return this.execBridge(["drafts"]);
  }

  analytics(): Record<string, unknown> {
    return this.execBridge(["analytics"]);
  }

  listTokens(): Record<string, unknown> {
    return this.execBridge(["token-list"]);
  }

  createToken(name: string, allowedKbs: string[] = ["*"], permissions: string[] = ["read", "write"]): Record<string, unknown> {
    return this.execBridge([
      "token-create",
      "--name",
      name,
      "--kbs",
      allowedKbs.join(","),
      "--permissions",
      permissions.join(","),
    ]);
  }

  revokeToken(tokenId: string): Record<string, unknown> {
    return this.execBridge(["token-revoke", "--id", tokenId]);
  }

  doctor(): Record<string, unknown> {
    return this.execBridge(["doctor"]);
  }
}
