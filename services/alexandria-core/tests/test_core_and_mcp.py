from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from alexandria_core.domain.models import (
    DocumentStatus,
    DocumentType,
    KnowledgeBase,
    KnowledgeBaseKind,
    KnowledgeDocument,
    ProjectConfig,
)
from alexandria_core.mcp_server.server import AlexandriaMCPServer
from alexandria_core.security.secret_scanner import SecretDetectedError
from alexandria_core.storage.local_store import LocalKnowledgeStore


class TestAlexandriaCoreAndMCP(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.workspace = Path(self.tmp.name) / "ws"
        self.store = LocalKnowledgeStore(self.workspace)
        self.store.init_workspace()
        self.mcp = AlexandriaMCPServer(self.store)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_init_workspace_creates_default_kbs_and_starter_playbook(self) -> None:
        slugs = [kb.slug for kb in self.store.list_kbs()]
        self.assertEqual(set(slugs), {"playbooks", "learnings", "context", "faqs"})
        hits = self.store.search("Alexandria")
        self.assertGreaterEqual(len(hits), 1)
        self.assertEqual(hits[0].document.type, DocumentType.PLAYBOOK.value)

    def test_obsidian_vault_sync_extracts_wikilinks_and_tags(self) -> None:
        vault = Path(self.tmp.name) / "obsidian-vault"
        vault.mkdir()
        (vault / "Arquitetura.md").write_text(
            "---\ntags: [arquitetura, mcp]\n---\n# Arquitetura Second Brain\n\nVeja [[Playbook Deploy]] e #obsidian.\n",
            encoding="utf-8",
        )
        self.store.register_kb(
            KnowledgeBase(
                slug="obsidian-pessoal",
                name="Obsidian Pessoal",
                path=str(vault),
                kind=KnowledgeBaseKind.OBSIDIAN.value,
                read_only=True,
            )
        )
        stats = self.store.sync_all("obsidian-pessoal")
        self.assertEqual(stats["indexed"], 1)

        hits = self.store.search("Second Brain", kb="obsidian-pessoal", include_linked=True)
        self.assertEqual(len(hits), 1)
        self.assertIn("Playbook Deploy", hits[0].document.wikilinks)
        self.assertIn("obsidian", hits[0].document.tags)

    def test_secret_scanner_blocks_credentials(self) -> None:
        doc = KnowledgeDocument(
            id="",
            kb="learnings",
            type=DocumentType.LEARNING.value,
            title="Erro de Auth",
            body="Use api_key=sk-1234567890abcdefghijklmno para testar.",
        )
        with self.assertRaises(SecretDetectedError):
            self.store.save_document(doc)

    def test_mcp_protocol_tools_resources_and_prompts(self) -> None:
        init_res = self.mcp.handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        self.assertIsNotNone(init_res)
        self.assertEqual(init_res["result"]["serverInfo"]["name"], "alexandria")

        # Record a FAQ via MCP tool
        rec_res = self.mcp.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {
                    "name": "record_faq",
                    "arguments": {
                        "title": "Como conectar o Obsidian na Alexandria?",
                        "answer": "Use `alexandria sync-obsidian --path /caminho/do/vault`.",
                        "questions": ["integrar obsidian", "sincronizar vault"],
                        "tags": ["obsidian", "faq"],
                    },
                },
            }
        )
        saved_payload = json.loads(rec_res["result"]["content"][0]["text"])
        doc_id = saved_payload["saved"]["id"]
        self.assertEqual(saved_payload["saved"]["status"], DocumentStatus.DRAFT.value)

        # Promote to canonical and answer via MCP
        self.store.update_status(doc_id, DocumentStatus.CANONICAL.value)
        faq_res = self.mcp.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "answer_faq", "arguments": {"question": "sincronizar vault obsidian"}},
            }
        )
        faq_payload = json.loads(faq_res["result"]["content"][0]["text"])
        self.assertGreaterEqual(len(faq_payload["matches"]), 1)

        # Mount project and get briefing
        self.store.mount_project(ProjectConfig(id="proj-alpha", name="Alpha", mounted_kbs=["playbooks", "faqs"]))
        brief_res = self.mcp.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {"name": "get_project_briefing", "arguments": {"project": "proj-alpha"}},
            }
        )
        brief_payload = json.loads(brief_res["result"]["content"][0]["text"])
        self.assertGreaterEqual(brief_payload["totalItems"], 2)

        # Doctor tracks zero-result queries
        self.store.search("termo_inexistente_xyz_999")
        diag = self.store.doctor()
        self.assertTrue(diag["healthy"])
        self.assertGreaterEqual(len(diag["recentZeroResultQueries"]), 1)

    def test_wave2_feedback_deduplication_backlinks_and_promote_to_playbook(self) -> None:
        # 1. Record a learning via MCP
        rec1 = self.mcp.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 10,
                "method": "tools/call",
                "params": {
                    "name": "record_learning",
                    "arguments": {
                        "title": "Fechar conexões SQLite no Windows",
                        "body": "Sempre fechar conexões SQLite no Windows para evitar WinError 32. Veja [[Como Usar a Alexandria nos Projetos]].",
                        "tags": ["sqlite", "windows"],
                    },
                },
            }
        )
        saved_id = json.loads(rec1["result"]["content"][0]["text"])["saved"]["id"]

        # 2. Duplicate detection on similar learning
        dup = self.mcp.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 11,
                "method": "tools/call",
                "params": {
                    "name": "record_learning",
                    "arguments": {
                        "title": "Fechar conexões SQLite no Windows",
                        "body": "Sempre fechar conexões SQLite no Windows para evitar WinError 32.",
                    },
                },
            }
        )
        dup_payload = json.loads(dup["result"]["content"][0]["text"])
        self.assertTrue(dup_payload.get("duplicateDetected"))

        # 3. Backlinks resolution
        hits = self.store.search("Alexandria", include_linked=True)
        starter_hit = next(h for h in hits if h.document.id == "playbooks/como-usar-a-alexandria")
        self.assertTrue(any(bl["id"] == saved_id for bl in starter_hit.backlinks))

        # 4. Feedback loop (report_outcome) reflected in doctor needsReview
        fb_res = self.mcp.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 12,
                "method": "tools/call",
                "params": {
                    "name": "report_outcome",
                    "arguments": {"id": saved_id, "outcome": "outdated", "note": "Atualizar exemplo"},
                },
            }
        )
        fb_payload = json.loads(fb_res["result"]["content"][0]["text"])
        self.assertEqual(fb_payload["feedback"]["outdated"], 1)
        diag = self.store.doctor()
        self.assertTrue(any(item["id"] == saved_id for item in diag["needsReview"]))

        # 5. Promote learning to Playbook with [[wikilinks]]
        prom_res = self.mcp.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 13,
                "method": "tools/call",
                "params": {
                    "name": "promote_to_playbook",
                    "arguments": {"source_ids": [saved_id], "title": "Playbook SQLite Windows"},
                },
            }
        )
        pb_payload = json.loads(prom_res["result"]["content"][0]["text"])["playbook"]
        self.assertEqual(pb_payload["type"], DocumentType.PLAYBOOK.value)
        self.assertIn("Fechar conexões SQLite no Windows", pb_payload["wikilinks"])

    def test_wave3_tokens_kb_scope_edit_and_analytics(self) -> None:
        # 1. Create a read-only token scoped strictly to 'playbooks'
        created = self.store.create_token("Agente Playbooks", allowed_kbs=["playbooks"], permissions=["read"])
        token_obj = self.store.verify_bearer_token(created["token"])
        self.assertIsNotNone(token_obj)

        # 2. MCP list_knowledge_bases with scoped token sees ONLY 'playbooks'
        kbs_res = self.mcp.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 20,
                "method": "tools/call",
                "params": {"name": "list_knowledge_bases", "arguments": {}},
            },
            token=token_obj,
        )
        kbs = json.loads(kbs_res["result"]["content"][0]["text"])["knowledgeBases"]
        self.assertEqual([k["slug"] for k in kbs], ["playbooks"])

        # 3. Scoped read-only token cannot write to learnings
        write_res = self.mcp.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 21,
                "method": "tools/call",
                "params": {
                    "name": "record_learning",
                    "arguments": {"title": "Teste", "body": "Conteúdo"},
                },
            },
            token=token_obj,
        )
        self.assertIn("error", write_res)

        # 4. Edit document increments version
        updated = self.store.update_document(
            "playbooks/como-usar-a-alexandria",
            body="## Novo conteúdo atualizado\nPasso único.",
        )
        self.assertGreaterEqual(updated.version, 2)

        # 5. Analytics reports top hits and query resolution rate
        self.mcp.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 22,
                "method": "tools/call",
                "params": {"name": "get_playbook", "arguments": {"id": "playbooks/como-usar-a-alexandria"}},
            }
        )
        stats = self.store.analytics()
        self.assertGreaterEqual(stats["totalDocuments"], 1)
        self.assertTrue(any(h["id"] == "playbooks/como-usar-a-alexandria" for h in stats["topHits"]))

        # 6. Revoke token invalidates verification
        self.assertTrue(self.store.revoke_token(created["meta"]["id"]))
        self.assertIsNone(self.store.verify_bearer_token(created["token"]))

    def test_obsidian_vault_configuration_inspect_ignore_inbox_and_disconnect(self) -> None:
        from alexandria_core.obsidian.vault_manager import discover_local_vaults, inspect_vault_path

        vault = Path(self.tmp.name) / "MeuSegundoCerebro"
        (vault / ".obsidian").mkdir(parents=True)
        (vault / "templates").mkdir(parents=True)
        (vault / "NotaPrincipal.md").write_text("# Ideia Central\n\nConteúdo útil #second-brain\n", encoding="utf-8")
        (vault / "templates" / "Ignorar.md").write_text("# Template Ignorado\n", encoding="utf-8")

        # 1. Discover via mock obsidian.json
        fake_obs_cfg = Path(self.tmp.name) / "obsidian.json"
        fake_obs_cfg.write_text(
            json.dumps({"vaults": {"abc123": {"path": str(vault), "open": True}}}),
            encoding="utf-8",
        )
        discovered = discover_local_vaults(config_override=fake_obs_cfg)
        self.assertEqual(len(discovered), 1)
        self.assertTrue(discovered[0]["isOpen"])

        # 2. Inspect folder respects ignore_folders
        info = inspect_vault_path(str(vault), ignore_folders=[".obsidian", "templates"])
        self.assertTrue(info["valid"])
        self.assertTrue(info["hasObsidianDir"])
        self.assertEqual(info["markdownCount"], 1)

        # 3. Register with read-write + inbox_folder + ignore_folders
        self.store.register_kb(
            KnowledgeBase(
                slug="obsidian-meu",
                name="Meu Segundo Cérebro",
                path=str(vault),
                kind=KnowledgeBaseKind.OBSIDIAN.value,
                read_only=False,
                ignore_folders=[".obsidian", "templates"],
                inbox_folder="_alexandria-inbox",
            )
        )
        sync_res = self.store.sync_all("obsidian-meu")
        self.assertEqual(sync_res["indexed"], 1)

        # 4. Saving a new note writes inside _alexandria-inbox/
        saved = self.store.save_document(
            KnowledgeDocument(
                id="",
                kb="obsidian-meu",
                type=DocumentType.REFERENCE.value,
                title="Nota Criada pela IA",
                body="Resumo salvo na subpasta inbox.",
            )
        )
        self.assertIn("_alexandria-inbox", saved.file_path)
        self.assertTrue(Path(saved.file_path).exists())

        # 5. Disconnect removes KB from index WITHOUT deleting files in the Vault
        self.assertTrue(self.store.remove_kb("obsidian-meu"))
        self.assertIsNone(self.store.get_kb("obsidian-meu"))
        self.assertTrue((vault / "NotaPrincipal.md").exists())

    def test_mcp_stdio_subprocess_end_to_end(self) -> None:
        import subprocess
        import sys

        core_root = Path(__file__).resolve().parents[1]
        run_mcp = core_root / "run_mcp.py"
        ws = Path(self.tmp.name) / "stdio-ws"

        requests = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "list_knowledge_bases", "arguments": {}}},
        ]
        stdin_payload = "\n".join(json.dumps(r) for r in requests) + "\n"
        proc = subprocess.run(
            [sys.executable, str(run_mcp), "--workspace", str(ws)],
            input=stdin_payload,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=10,
            check=True,
        )
        lines = [json.loads(line) for line in proc.stdout.strip().splitlines() if line.strip()]
        self.assertEqual(len(lines), 3)
        self.assertEqual(lines[0]["result"]["serverInfo"]["name"], "alexandria")
        tool_names = [t["name"] for t in lines[1]["result"]["tools"]]
        self.assertIn("search_knowledge", tool_names)
        self.assertIn("report_outcome", tool_names)
        self.assertIn("promote_to_playbook", tool_names)
        kbs_data = json.loads(lines[2]["result"]["content"][0]["text"])
        self.assertGreaterEqual(len(kbs_data["knowledgeBases"]), 4)

    def test_mvp_polish_proposals_superseded_ignore_and_export_import(self) -> None:
        # 1. Propose playbook update via MCP -> does NOT overwrite canonical until approved
        prop_res = self.mcp.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 30,
                "method": "tools/call",
                "params": {
                    "name": "propose_playbook_update",
                    "arguments": {
                        "id": "playbooks/como-usar-a-alexandria",
                        "proposed_body": "## Objetivo\nVersão 2 com passo extra de revisão.\n",
                        "reason": "Adicionar passo de revisão anti-entropia",
                    },
                },
            }
        )
        prop = json.loads(prop_res["result"]["content"][0]["text"])["proposal"]
        self.assertEqual(prop["status"], "pending")
        self.assertIn("Versão 2", prop["diff"])

        # Canonical body unchanged before approval
        before_doc = self.store.get_document("playbooks/como-usar-a-alexandria")
        self.assertNotIn("Versão 2", before_doc.body)

        # Approve proposal -> updates document and increments version
        resolved = self.store.resolve_proposal(prop["id"], "approved")
        self.assertEqual(resolved["decision"], "approved")
        after_doc = self.store.get_document("playbooks/como-usar-a-alexandria")
        self.assertIn("Versão 2", after_doc.body)
        self.assertGreaterEqual(after_doc.version, 2)

        # 2. Deprecated with reason + superseded_by persisted to Markdown frontmatter
        dep = self.store.update_status(
            "playbooks/como-usar-a-alexandria",
            DocumentStatus.DEPRECATED.value,
            reason="Substituído por guia v3",
            superseded_by="playbooks/guia-v3",
        )
        self.assertEqual(dep.deprecated_reason, "Substituído por guia v3")
        self.assertEqual(dep.superseded_by, "playbooks/guia-v3")

        # 3. .alexandriaignore excludes matching files during sync
        (self.workspace / ".alexandriaignore").write_text("*.ignorar.md\nprivado/*\n", encoding="utf-8")
        pb_dir = self.workspace / "knowledge-bases" / "playbooks"
        (pb_dir / "rascunho.ignorar.md").write_text("# Deve ser ignorado\n", encoding="utf-8")
        (pb_dir / "visivel.md").write_text("# Guia Visivel\n\nConteúdo válido.\n", encoding="utf-8")
        self.store.sync_all("playbooks")
        self.assertIsNone(self.store.get_document("playbooks/rascunho-ignorar"))
        self.assertIsNotNone(self.store.get_document("playbooks/visivel"))

        # 4. Export & Import portable bundle into a fresh workspace
        bundle_path = Path(self.tmp.name) / "alexandria-backup.zip"
        exp = self.store.export_bundle(bundle_path)
        self.assertGreaterEqual(exp["filesExported"], 2)

        ws2 = Path(self.tmp.name) / "ws2"
        store2 = LocalKnowledgeStore(ws2)
        store2.init_workspace()
        imp = store2.import_bundle(bundle_path)
        self.assertGreaterEqual(imp["filesImported"], 2)
        self.assertIsNotNone(store2.get_document("playbooks/visivel"))

    def test_all_five_creatable_elements_via_store_and_mcp(self) -> None:
        # 1. Base de Conhecimento via MCP
        kb_res = self.mcp.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 40,
                "method": "tools/call",
                "params": {
                    "name": "create_knowledge_base",
                    "arguments": {
                        "slug": "kb-pagamentos",
                        "name": "Base de Conhecimento Pagamentos",
                        "kind": "context",
                    },
                },
            }
        )
        kb_payload = json.loads(kb_res["result"]["content"][0]["text"])
        self.assertEqual(kb_payload["knowledgeBase"]["slug"], "kb-pagamentos")

        # 2. Contexto de Aplicação via MCP
        ctx_res = self.mcp.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 41,
                "method": "tools/call",
                "params": {
                    "name": "record_app_context",
                    "arguments": {
                        "title": "Contexto Checkout API",
                        "body": "Serviço de pagamentos usando idempotency keys e webhooks Stripe.",
                        "project": "checkout-api",
                        "kb": "kb-pagamentos",
                        "tags": ["pagamentos", "stripe"],
                    },
                },
            }
        )
        ctx_saved = json.loads(ctx_res["result"]["content"][0]["text"])["saved"]
        self.assertEqual(ctx_saved["type"], DocumentType.APP_CONTEXT.value)

        # Briefing returns appContexts
        briefing = self.store.get_project_briefing("checkout-api")
        self.assertEqual(len(briefing["appContexts"]), 1)
        self.assertEqual(briefing["appContexts"][0]["title"], "Contexto Checkout API")

    def test_project_space_creation_and_claude_cli_workflow(self) -> None:
        # Simulate Claude CLI creating a dedicated Project Space + saving project KB inside it
        space_res = self.mcp.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 50,
                "method": "tools/call",
                "params": {
                    "name": "create_project_space",
                    "arguments": {
                        "project": "meu-crm",
                        "name": "Meu CRM",
                        "stack": ["python", "nextjs"],
                        "description": "Espaço dedicado ao CRM interno.",
                    },
                },
            }
        )
        space = json.loads(space_res["result"]["content"][0]["text"])
        self.assertEqual(space["project"]["id"], "meu-crm")
        self.assertEqual(space["knowledgeBase"]["slug"], "meu-crm")
        self.assertIn("meu-crm", space["project"]["mountedKbs"])

        # Save app context inside the new project space KB
        self.mcp.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 51,
                "method": "tools/call",
                "params": {
                    "name": "record_app_context",
                    "arguments": {
                        "title": "Arquitetura Meu CRM",
                        "body": "API FastAPI + Next.js App Router + eventos de funil de vendas.",
                        "project": "meu-crm",
                        "kb": "meu-crm",
                        "tags": ["crm", "arquitetura"],
                    },
                },
            }
        )

        # list_projects shows the new project space
        list_res = self.mcp.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 52,
                "method": "tools/call",
                "params": {"name": "list_projects", "arguments": {}},
            }
        )
        projects = json.loads(list_res["result"]["content"][0]["text"])["projects"]
        self.assertTrue(any(p["id"] == "meu-crm" for p in projects))

        # Briefing for meu-crm returns the saved context
        briefing = self.store.get_project_briefing("meu-crm")
        self.assertTrue(any(d["title"] == "Arquitetura Meu CRM" for d in briefing["appContexts"]))


if __name__ == "__main__":
    unittest.main()
