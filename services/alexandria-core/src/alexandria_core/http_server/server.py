from __future__ import annotations

import json
import secrets
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from alexandria_core.domain.models import (
    DocumentStatus,
    DocumentType,
    KnowledgeBase,
    KnowledgeBaseKind,
    KnowledgeDocument,
    ProjectConfig,
    Scope,
)
from alexandria_core.http_server.ui import UI_HTML
from alexandria_core.mcp_server.server import AlexandriaMCPServer
from alexandria_core.obsidian.vault_manager import discover_local_vaults, inspect_vault_path
from alexandria_core.security.secret_scanner import SecretDetectedError
from alexandria_core.storage.local_store import LocalKnowledgeStore


def seed_demo_content(store: LocalKnowledgeStore) -> None:
    """Populate rich sample items (Playbook, Learning, Context, FAQ) if workspace is fresh."""
    store.init_workspace()
    if store.get_document("learnings/sqlite-windows-file-lock") is None:
        store.save_document(
            KnowledgeDocument(
                id="learnings/sqlite-windows-file-lock",
                kb="learnings",
                type=DocumentType.LEARNING.value,
                subtype="bugfix",
                title="Fechar conexões SQLite explicitamente no Windows",
                scope=Scope.PROJECT.value,
                project="alexandria-demo",
                status=DocumentStatus.CANONICAL.value,
                tags=["sqlite", "windows", "python"],
                body=(
                    "## Contexto\n"
                    "No Python, `with sqlite3.connect(...) as conn:` gerencia transações, mas não fecha o handle do arquivo.\n\n"
                    "## Solução\n"
                    "Usar `@contextmanager` com `try / commit / rollback / finally: conn.close()` para evitar `WinError 32`.\n"
                    "Relacionado: [[Como Usar a Alexandria nos Projetos]]."
                ),
            )
        )
    if store.get_document("context/arquitetura-mcp-first") is None:
        store.save_document(
            KnowledgeDocument(
                id="context/arquitetura-mcp-first",
                kb="context",
                type=DocumentType.APP_CONTEXT.value,
                subtype="note",
                title="Contexto de Aplicação — Arquitetura MCP-First da Alexandria",
                scope=Scope.PROJECT.value,
                project="alexandria-demo",
                status=DocumentStatus.VALIDATED.value,
                tags=["arquitetura", "mcp", "obsidian", "second-brain"],
                body=(
                    "## Princípios\n"
                    "- **Local-First:** Markdown + YAML frontmatter como fonte de verdade, compatível com Obsidian.\n"
                    "- **MCP-First:** Agentes consultam e registram aprendizados via protocolo nativo.\n"
                    "- **Multi-Repo Ready:** Módulos separados (`contracts`, `alexandria-core`, `alexandria-sdk`, `alexandria-cli`).\n"
                ),
            )
        )
    if store.get_document("faqs/como-conectar-obsidian") is None:
        store.save_document(
            KnowledgeDocument(
                id="faqs/como-conectar-obsidian",
                kb="faqs",
                type=DocumentType.FAQ.value,
                subtype="qa",
                title="Como conectar meu Vault do Obsidian na Alexandria?",
                scope=Scope.GLOBAL.value,
                status=DocumentStatus.CANONICAL.value,
                tags=["obsidian", "faq", "second-brain"],
                questions=["sincronizar obsidian", "integrar vault", "second brain"],
                body=(
                    "Execute pela CLI:\n\n"
                    "```bash\n"
                    "node packages/alexandria-cli/src/cli.ts sync-obsidian --workspace <dir> --slug meu-vault --path <caminho-do-vault>\n"
                    "```\n\n"
                    "A Alexandria indexa as notas de forma não destrutiva, preservando `[[wikilinks]]`, `#tags` e YAML frontmatter."
                ),
            )
        )
    store.mount_project(
        ProjectConfig(
            id="alexandria-demo",
            name="Alexandria Demo",
            mounted_kbs=["playbooks", "learnings", "context", "faqs"],
            stack=["python", "typescript", "sqlite", "mcp"],
        )
    )


def create_server(
    store: LocalKnowledgeStore,
    host: str = "127.0.0.1",
    port: int = 8787,
    require_auth: bool = False,
) -> ThreadingHTTPServer:
    mcp_server = AlexandriaMCPServer(store)
    brand_dir = Path(__file__).resolve().parents[5] / "brand"
    brand_assets: dict[str, tuple[Path, str]] = {
        "/brand/tokens.css": (brand_dir / "tokens" / "alexandria-tokens.css", "text/css; charset=utf-8"),
        "/brand/favicon.svg": (brand_dir / "logos" / "favicon.svg", "image/svg+xml"),
        "/brand/logo-light.svg": (brand_dir / "logos" / "alexandria-horizontal-light.svg", "image/svg+xml"),
        "/brand/logo-dark.svg": (brand_dir / "logos" / "alexandria-horizontal-dark.svg", "image/svg+xml"),
        "/brand/mark-dark.svg": (brand_dir / "logos" / "alexandria-mark-dark.svg", "image/svg+xml"),
        "/brand/mark-light.svg": (brand_dir / "logos" / "alexandria-mark-light.svg", "image/svg+xml"),
    }

    class Handler(BaseHTTPRequestHandler):
        def _send_json(self, status: int, payload: Any) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _read_json(self) -> dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            return json.loads(raw.decode("utf-8"))

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            if parsed.path == "/":
                raw = UI_HTML.encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return

            if parsed.path in brand_assets:
                asset_path, content_type = brand_assets[parsed.path]
                if asset_path.exists():
                    raw = asset_path.read_bytes()
                    self.send_response(HTTPStatus.OK)
                    self.send_header("Content-Type", content_type)
                    self.send_header("Content-Length", str(len(raw)))
                    self.end_headers()
                    self.wfile.write(raw)
                    return

            if parsed.path == "/api/health":
                self._send_json(HTTPStatus.OK, {"ok": True, "service": "alexandria"})
                return

            if parsed.path == "/api/kbs":
                self._send_json(HTTPStatus.OK, {"knowledgeBases": [kb.to_dict() for kb in store.list_kbs()]})
                return

            if parsed.path == "/api/projects":
                self._send_json(HTTPStatus.OK, {"projects": [p.to_dict() for p in store.list_projects()]})
                return

            if parsed.path == "/api/drafts":
                self._send_json(HTTPStatus.OK, {"drafts": store.list_drafts()})
                return

            if parsed.path == "/api/proposals":
                self._send_json(HTTPStatus.OK, {"proposals": store.list_proposals("pending")})
                return

            if parsed.path == "/api/search":
                qs = parse_qs(parsed.query)
                query = qs.get("q", [""])[0]
                kb = qs.get("kb", [""])[0] or None
                doc_type = qs.get("type", [""])[0] or None
                project = qs.get("project", [""])[0] or None
                detail = qs.get("detail", ["summary"])[0]
                hits = store.search(
                    query=query,
                    kb=kb,
                    project=project,
                    doc_type=doc_type,
                    include_linked=True,
                    limit=20,
                )
                self._send_json(
                    HTTPStatus.OK,
                    {"count": len(hits), "results": [h.to_dict(summary_only=detail != "full") for h in hits]},
                )
                return

            if parsed.path == "/api/doctor":
                self._send_json(HTTPStatus.OK, store.doctor())
                return

            if parsed.path == "/api/analytics":
                self._send_json(HTTPStatus.OK, store.analytics())
                return

            if parsed.path == "/api/tokens":
                self._send_json(HTTPStatus.OK, {"tokens": [t.to_public_dict() for t in store.list_tokens()]})
                return

            if parsed.path == "/api/obsidian/discover":
                connected = [kb.to_dict() for kb in store.list_kbs() if kb.kind == KnowledgeBaseKind.OBSIDIAN.value]
                counts_map = {item["kb"]: item["count"] for item in store.analytics().get("byKb", [])}
                for item in connected:
                    item["indexedCount"] = counts_map.get(item["slug"], 0)
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "discoveredVaults": discover_local_vaults(),
                        "connectedVaults": connected,
                    },
                )
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint não encontrado"})

        def do_POST(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            try:
                body = self._read_json()
            except Exception as exc:  # noqa: BLE001
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": f"JSON inválido: {exc}"})
                return

            if parsed.path == "/mcp":
                auth_header = self.headers.get("Authorization", "")
                token_obj = None
                if auth_header.lower().startswith("bearer "):
                    raw_token = auth_header[7:].strip()
                    token_obj = store.verify_bearer_token(raw_token)
                    if not token_obj:
                        self._send_json(HTTPStatus.UNAUTHORIZED, {"error": "Token Bearer inválido ou revogado."})
                        return
                elif require_auth:
                    self._send_json(HTTPStatus.UNAUTHORIZED, {"error": "Authorization: Bearer <token> obrigatório."})
                    return

                session_id = self.headers.get("Mcp-Session-Id") or f"alx-sess-{secrets.token_hex(6)}"
                response = mcp_server.handle_request(body, token=token_obj)
                raw = json.dumps(response or {"ok": True}, ensure_ascii=False).encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Mcp-Session-Id", session_id)
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return

            if parsed.path == "/api/tokens":
                name = str(body.get("name", "")).strip()
                if not name:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Informe o nome do token."})
                    return
                allowed = body.get("allowedKbs") or ["*"]
                perms = body.get("permissions") or ["read", "write"]
                created = store.create_token(name=name, allowed_kbs=list(allowed), permissions=list(perms))
                self._send_json(HTTPStatus.CREATED, created)
                return

            if parsed.path == "/api/tokens/revoke":
                revoked = store.revoke_token(str(body.get("id", "")))
                self._send_json(HTTPStatus.OK, {"revoked": revoked})
                return

            if parsed.path == "/api/documents/update":
                try:
                    doc = store.update_document(
                        str(body["id"]),
                        title=body.get("title"),
                        body=body.get("body"),
                        tags=body.get("tags"),
                        status=body.get("status"),
                    )
                    self._send_json(HTTPStatus.OK, {"document": doc.to_dict(summary_only=False)})
                except SecretDetectedError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                except Exception as exc:  # noqa: BLE001
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            if parsed.path == "/api/sync":
                self._send_json(HTTPStatus.OK, store.sync_all(kb_slug=body.get("kb")))
                return

            if parsed.path == "/api/obsidian/inspect":
                raw_path = str(body.get("path", ""))
                ignore_folders = body.get("ignoreFolders")
                result = inspect_vault_path(raw_path, ignore_folders=ignore_folders)
                self._send_json(HTTPStatus.OK if result.get("valid") else HTTPStatus.BAD_REQUEST, result)
                return

            if parsed.path == "/api/obsidian/disconnect":
                slug = str(body.get("slug", "")).strip()
                removed = store.remove_kb(slug)
                self._send_json(HTTPStatus.OK, {"disconnected": removed, "slug": slug})
                return

            if parsed.path == "/api/projects":
                proj_id = str(body.get("project", "")).strip()
                name = str(body.get("name", "")).strip()
                if not proj_id or not name:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Informe o ID e o nome do Espaço de Projeto."})
                    return
                created = store.create_project_space(
                    proj_id,
                    name,
                    description=str(body.get("description", "")),
                    stack=list(body.get("stack", [])),
                    extra_kbs=list(body.get("extraKbs", [])),
                )
                self._send_json(HTTPStatus.CREATED, created)
                return

            if parsed.path == "/api/kbs":
                slug = str(body.get("slug", "")).strip().lower()
                name = str(body.get("name", "")).strip()
                kb_path = str(body.get("path", "")).strip() or f"knowledge-bases/{slug}"
                kind = str(body.get("kind", KnowledgeBaseKind.MIXED.value))
                if not slug or not name:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Informe slug e nome da Knowledge Base."})
                    return
                ignore_folders = body.get("ignoreFolders") or [".obsidian", ".trash", ".git"]
                inbox_folder = str(body.get("inboxFolder", "")).strip()
                kb = store.register_kb(
                    KnowledgeBase(
                        slug=slug,
                        name=name,
                        path=kb_path,
                        kind=kind,
                        description=str(body.get("description", "")),
                        read_only=bool(body.get("readOnly", kind == KnowledgeBaseKind.OBSIDIAN.value)),
                        ignore_folders=[str(f).strip() for f in ignore_folders if str(f).strip()],
                        inbox_folder=inbox_folder,
                    )
                )
                sync_res = store.sync_all(kb.slug)
                self._send_json(HTTPStatus.CREATED, {"knowledgeBase": kb.to_dict(), "sync": sync_res})
                return

            if parsed.path == "/api/documents":
                title = str(body.get("title", "")).strip()
                content = str(body.get("body", "")).strip()
                doc_type = str(body.get("type", DocumentType.LEARNING.value))
                if not title or not content:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Informe título e conteúdo."})
                    return
                if not body.get("force"):
                    duplicates = store.find_similar_documents(title, content, doc_type=doc_type)
                    if duplicates:
                        self._send_json(
                            HTTPStatus.CONFLICT,
                            {
                                "duplicateDetected": True,
                                "error": "Já existe conhecimento parecido na Alexandria. Revise os candidatos abaixo ou clique em 'Salvar mesmo assim'.",
                                "candidates": duplicates,
                            },
                        )
                        return
                try:
                    project_val = str(body.get("project", "")).strip() or None
                    questions_val = [str(q).strip() for q in (body.get("questions") or []) if str(q).strip()]
                    doc = store.save_document(
                        KnowledgeDocument(
                            id="",
                            kb=str(body.get("kb", "learnings")),
                            type=doc_type,
                            subtype=str(body.get("subtype", "")).strip() or None,
                            title=title,
                            body=content,
                            scope=Scope.PROJECT.value if project_val else Scope.GLOBAL.value,
                            project=project_val,
                            status=DocumentStatus.DRAFT.value,
                            tags=list(body.get("tags", [])),
                            questions=questions_val,
                        )
                    )
                    self._send_json(HTTPStatus.CREATED, {"document": doc.to_dict(summary_only=False)})
                except SecretDetectedError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                except Exception as exc:  # noqa: BLE001
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            if parsed.path == "/api/documents/feedback":
                try:
                    res = store.report_outcome(
                        str(body["id"]),
                        str(body["outcome"]),
                        note=str(body.get("note", "")),
                    )
                    self._send_json(HTTPStatus.OK, res)
                except Exception as exc:  # noqa: BLE001
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            if parsed.path == "/api/documents/promote":
                try:
                    pb = store.promote_to_playbook(
                        list(body["sourceIds"]),
                        str(body["title"]),
                        kb=str(body.get("kb", "playbooks")),
                    )
                    self._send_json(HTTPStatus.CREATED, {"playbook": pb.to_dict(summary_only=False)})
                except Exception as exc:  # noqa: BLE001
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            if parsed.path == "/api/proposals":
                try:
                    prop = store.propose_playbook_update(
                        str(body["id"]),
                        str(body["proposedBody"]),
                        reason=str(body.get("reason", "")),
                        proposed_title=body.get("proposedTitle"),
                    )
                    self._send_json(HTTPStatus.CREATED, {"proposal": prop})
                except Exception as exc:  # noqa: BLE001
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            if parsed.path == "/api/proposals/resolve":
                try:
                    res = store.resolve_proposal(str(body["id"]), str(body["decision"]))
                    self._send_json(HTTPStatus.OK, res)
                except Exception as exc:  # noqa: BLE001
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            if parsed.path == "/api/documents/status":
                try:
                    doc = store.update_status(
                        str(body["id"]),
                        str(body["status"]),
                        reason=body.get("reason"),
                        superseded_by=body.get("supersededBy"),
                    )
                    self._send_json(HTTPStatus.OK, {"document": doc.to_dict(summary_only=True)})
                except Exception as exc:  # noqa: BLE001
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint não encontrado"})

    return ThreadingHTTPServer((host, port), Handler)
