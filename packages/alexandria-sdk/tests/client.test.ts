import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { AlexandriaClient } from "../src/index.ts";

test("AlexandriaClient (TS SDK) integrates cleanly with alexandria-core (Python)", () => {
  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), "alexandria-sdk-"));
  const workspace = path.join(tmpDir, "ws");
  const vault = path.join(tmpDir, "vault");
  fs.mkdirSync(vault, { recursive: true });
  fs.writeFileSync(
    path.join(vault, "NotaObsidian.md"),
    "# Nota do Segundo Cérebro\n\nConhecimento conectado com [[Playbook]]. #second-brain\n",
    "utf-8"
  );

  try {
    const client = new AlexandriaClient({ workspaceDir: workspace });
    client.initWorkspace();

    const { knowledgeBases } = client.listKnowledgeBases();
    assert.ok(knowledgeBases.some((kb) => kb.slug === "playbooks"));
    assert.ok(knowledgeBases.some((kb) => kb.slug === "faqs"));

    client.registerKnowledgeBase({
      slug: "meu-obsidian",
      name: "Meu Obsidian",
      path: vault,
      kind: "obsidian",
      readOnly: true,
    });
    client.sync("meu-obsidian");

    const found = client.search("Segundo Cérebro", { kb: "meu-obsidian" });
    assert.equal(found.count, 1);
    assert.equal(found.results[0].title, "Nota do Segundo Cérebro");

    const health = client.doctor();
    assert.equal(health.healthy, true);
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
});
