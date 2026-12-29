from __future__ import annotations

import json
import sys
from typing import Any

from alexandria_core import __version__
from alexandria_core.domain.models import (
    DocumentStatus,
    DocumentType,
    KnowledgeBase,
    KnowledgeBaseKind,
    KnowledgeDocument,
    Scope,
)
from alexandria_core.security.auth import AccessToken
from alexandria_core.security.secret_scanner import SecretDetectedError
from alexandria_core.storage.local_store import LocalKnowledgeStore

PROTOCOL_VERSION = "2024-11-05"


class AlexandriaMCPServer:
    """Zero-dependency MCP JSON-RPC 2.0 stdio server for Alexandria."""

    def __init__(self, store: LocalKnowledgeStore) -> None:
        self.store = store

    def get_tools(self) -> list[dict[str, Any]]:
        return [
            {
                "name": "list_knowledge_bases",
                "description": "Lista todas as Knowledge Bases (playbooks, learnings, contexto, Obsidian, FAQs) configuradas na Alexandria.",
                "inputSchema": {"type": "object", "properties": {}},
            },
            {
                "name": "search_knowledge",
                "description": "Busca em playbooks, aprendizados, notas de contexto/Obsidian e FAQs com ranqueamento contextual.",
                "inputSchema": {
                    "type": "object",
                    "required": ["query"],
                    "properties": {
                        "query": {"type": "string", "description": "Termo ou pergunta de busca."},
                        "kb": {"type": "string", "description": "Slug opcional de uma Knowledge Base específica."},
                        "project": {"type": "string", "description": "ID do projeto atual para priorização contextual."},
                        "type": {
                            "type": "string",
                            "enum": ["playbook", "learning", "app_context", "reference", "faq"],
                        },
                        "include_linked": {"type": "boolean", "default": False},
                        "detail": {"type": "string", "enum": ["summary", "full"], "default": "summary"},
                        "limit": {"type": "integer", "default": 8},
                    },
                },
            },
            {
                "name": "get_playbook",
                "description": "Obtém o conteúdo completo de um playbook pelo ID ou título.",
                "inputSchema": {
                    "type": "object",
                    "required": ["id"],
                    "properties": {"id": {"type": "string"}},
                },
            },
            {
                "name": "get_project_briefing",
                "description": "Retorna um briefing compacto dos playbooks, aprendizados, referências e FAQs relevantes para um projeto.",
                "inputSchema": {
                    "type": "object",
                    "required": ["project"],
                    "properties": {
                        "project": {"type": "string"},
                        "limit": {"type": "integer", "default": 10},
                    },
                },
            },
            {
                "name": "answer_faq",
                "description": "Busca respostas canônicas para dúvidas do usuário na base de FAQs e Knowledge Bases.",
                "inputSchema": {
                    "type": "object",
                    "required": ["question"],
                    "properties": {
                        "question": {"type": "string"},
                        "kb": {"type": "string"},
                    },
                },
            },
            {
                "name": "record_learning",
                "description": "Registra um novo aprendizado (decision, bugfix, pattern, antipattern, gotcha) como draft compatível com Obsidian.",
                "inputSchema": {
                    "type": "object",
                    "required": ["title", "body"],
                    "properties": {
                        "title": {"type": "string"},
                        "body": {"type": "string"},
                        "subtype": {
                            "type": "string",
                            "enum": ["decision", "bugfix", "pattern", "antipattern", "gotcha"],
                            "default": "pattern",
                        },
                        "kb": {"type": "string", "default": "learnings"},
                        "project": {"type": "string"},
                        "tags": {"type": "array", "items": {"type": "string"}},
                    },
                },
            },
            {
                "name": "record_faq",
                "description": "Registra uma nova dúvida frequente do usuário e sua resposta na base de FAQs.",
                "inputSchema": {
                    "type": "object",
                    "required": ["title", "answer"],
                    "properties": {
                        "title": {"type": "string", "description": "Pergunta principal."},
                        "answer": {"type": "string", "description": "Resposta estruturada em Markdown."},
                        "questions": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Variações comuns da mesma dúvida.",
                        },
                        "kb": {"type": "string", "default": "faqs"},
                        "tags": {"type": "array", "items": {"type": "string"}},
                    },
                },
            },
            {
                "name": "sync_knowledge_bases",
                "description": "Reindexa arquivos Markdown das Knowledge Bases (incluindo vaults do Obsidian).",
                "inputSchema": {
                    "type": "object",
                    "properties": {"kb": {"type": "string"}},
                },
            },
            {
                "name": "report_outcome",
                "description": "Registra feedback de eficácia (helpful, failed, outdated) de um playbook, aprendizado ou FAQ para o loop anti-entropia.",
                "inputSchema": {
                    "type": "object",
                    "required": ["id", "outcome"],
                    "properties": {
                        "id": {"type": "string", "description": "ID do documento."},
                        "outcome": {"type": "string", "enum": ["helpful", "failed", "outdated"]},
                        "note": {"type": "string", "description": "Justificativa opcional."},
                    },
                },
            },
            {
                "name": "promote_to_playbook",
                "description": "Consolida um ou mais aprendizados/FAQs em um rascunho de Playbook conectado via [[wikilinks]].",
                "inputSchema": {
                    "type": "object",
                    "required": ["source_ids", "title"],
                    "properties": {
                        "source_ids": {"type": "array", "items": {"type": "string"}},
                        "title": {"type": "string"},
                        "kb": {"type": "string", "default": "playbooks"},
                        "project": {"type": "string"},
                    },
                },
            },
            {
                "name": "save_reference_note",
                "description": "Salva uma nota de contexto/referência (Second Brain) em uma Knowledge Base.",
                "inputSchema": {
                    "type": "object",
                    "required": ["title", "body"],
                    "properties": {
                        "title": {"type": "string"},
                        "body": {"type": "string"},
                        "kb": {"type": "string", "default": "context"},
                        "tags": {"type": "array", "items": {"type": "string"}},
                    },
                },
            },
            {
                "name": "list_projects",
                "description": "Lista todos os Espaços de Projetos configurados na Alexandria e suas Knowledge Bases montadas.",
                "inputSchema": {"type": "object", "properties": {}},
            },
            {
                "name": "create_project_space",
                "description": "Cria um Espaço de Projeto na Alexandria com uma Base de Conhecimento dedicada (kb://<project>) já montada para guardar contextos, aprendizados e FAQs daquele projeto.",
                "inputSchema": {
                    "type": "object",
                    "required": ["project", "name"],
                    "properties": {
                        "project": {"type": "string", "description": "ID kebab-case do projeto (ex: checkout-api)."},
                        "name": {"type": "string", "description": "Nome legível do projeto."},
                        "description": {"type": "string", "description": "Descrição opcional do projeto."},
                        "stack": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Tecnologias/stack do projeto (ex: ['python', 'nextjs', 'postgres']).",
                        },
                        "extra_kbs": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Slugs extras de KBs para montar neste espaço.",
                        },
                    },
                },
            },
            {
                "name": "create_knowledge_base",
                "description": "Cria uma nova Base de Conhecimento (Knowledge Base) na Alexandria.",
                "inputSchema": {
                    "type": "object",
                    "required": ["slug", "name"],
                    "properties": {
                        "slug": {"type": "string", "description": "Identificador kebab-case (ex: kb-pagamentos)."},
                        "name": {"type": "string", "description": "Nome legível da Base de Conhecimento."},
                        "kind": {
                            "type": "string",
                            "enum": ["playbooks", "learnings", "context", "obsidian", "faq", "mixed"],
                            "default": "mixed",
                        },
                        "description": {"type": "string"},
                        "scope": {"type": "string", "enum": ["global", "project", "personal"], "default": "global"},
                    },
                },
            },
            {
                "name": "record_app_context",
                "description": "Registra um Contexto de Aplicação (arquitetura, domínio, stack, regras de negócio) para apoiar agentes de IA.",
                "inputSchema": {
                    "type": "object",
                    "required": ["title", "body"],
                    "properties": {
                        "title": {"type": "string"},
                        "body": {"type": "string"},
                        "project": {"type": "string", "description": "ID da aplicação ou projeto."},
                        "kb": {"type": "string", "default": "context"},
                        "tags": {"type": "array", "items": {"type": "string"}},
                    },
                },
            },
            {
                "name": "propose_playbook_update",
                "description": "Envia uma proposta de atualização para um playbook existente (gera diff na Inbox sem sobrescrever o canônico até aprovação humana).",
                "inputSchema": {
                    "type": "object",
                    "required": ["id", "proposed_body"],
                    "properties": {
                        "id": {"type": "string", "description": "ID do playbook alvo."},
                        "proposed_body": {"type": "string", "description": "Novo conteúdo Markdown proposto."},
                        "proposed_title": {"type": "string", "description": "Novo título opcional."},
                        "reason": {"type": "string", "description": "Motivo da proposta de alteração."},
                    },
                },
            },
        ]

    def get_prompts(self) -> list[dict[str, Any]]:
        return [
            {
                "name": "start-task-with-context",
                "description": "Consulta o briefing do projeto e playbooks relevantes antes de iniciar uma tarefa.",
                "arguments": [
                    {"name": "project", "description": "ID do projeto", "required": True},
                    {"name": "task", "description": "Descrição da tarefa", "required": True},
                ],
            },
            {
                "name": "capture-retrospective",
                "description": "Extrai aprendizados, decisões e possíveis FAQs ao final de uma tarefa ou bug resolvido.",
                "arguments": [
                    {"name": "project", "description": "ID do projeto", "required": False},
                ],
            },
            {
                "name": "answer-user-question",
                "description": "Responde uma dúvida do usuário consultando FAQs e Knowledge Bases da Alexandria.",
                "arguments": [
                    {"name": "question", "description": "Dúvida do usuário", "required": True},
                ],
            },
        ]

    def _handle_tool_call(
        self, name: str, args: dict[str, Any], token: AccessToken | None = None
    ) -> dict[str, Any]:
        def check_kb_read(kb_slug: str | None) -> None:
            if token and kb_slug and not token.allows_kb(kb_slug):
                raise PermissionError(f"Token '{token.name}' não tem acesso à Knowledge Base '{kb_slug}'.")

        def check_kb_write(kb_slug: str) -> None:
            if token:
                if not token.allows_write():
                    raise PermissionError(f"Token '{token.name}' possui apenas permissão de leitura.")
                if not token.allows_kb(kb_slug):
                    raise PermissionError(f"Token '{token.name}' não pode gravar na Knowledge Base '{kb_slug}'.")

        if name == "list_knowledge_bases":
            kbs = [kb for kb in self.store.list_kbs() if not token or token.allows_kb(kb.slug)]
            result: Any = {"knowledgeBases": [kb.to_dict() for kb in kbs]}
        elif name == "search_knowledge":
            check_kb_read(args.get("kb"))
            hits = self.store.search(
                query=args["query"],
                kb=args.get("kb"),
                project=args.get("project"),
                doc_type=args.get("type"),
                include_linked=bool(args.get("include_linked", False)),
                limit=int(args.get("limit", 8)),
            )
            if token:
                hits = [h for h in hits if token.allows_kb(h.document.kb)]
            for h in hits[:3]:
                self.store.get_document(h.document.id, log_channel="mcp")
            summary_only = args.get("detail", "summary") != "full"
            result = {"count": len(hits), "results": [h.to_dict(summary_only=summary_only) for h in hits]}
        elif name == "get_playbook":
            doc = self.store.get_document(args["id"], log_channel="mcp")
            if not doc:
                return {
                    "isError": True,
                    "content": [{"type": "text", "text": f"Playbook '{args['id']}' não encontrado."}],
                }
            check_kb_read(doc.kb)
            result = doc.to_dict(summary_only=False)
        elif name == "get_project_briefing":
            briefing = self.store.get_project_briefing(args["project"], limit=int(args.get("limit", 10)))
            if token:
                for key in ("playbooks", "learnings", "appContexts", "references", "faqs"):
                    briefing[key] = [d for d in briefing[key] if token.allows_kb(d["kb"])]
                briefing["totalItems"] = sum(
                    len(briefing[k]) for k in ("playbooks", "learnings", "appContexts", "references", "faqs")
                )
            result = briefing
        elif name == "answer_faq":
            check_kb_read(args.get("kb"))
            hits = self.store.search(
                query=args["question"],
                kb=args.get("kb"),
                doc_type=DocumentType.FAQ.value,
                limit=5,
            )
            if not hits:
                hits = self.store.search(query=args["question"], kb=args.get("kb"), limit=5)
            if token:
                hits = [h for h in hits if token.allows_kb(h.document.kb)]
            for h in hits[:2]:
                self.store.get_document(h.document.id, log_channel="mcp")
            result = {
                "question": args["question"],
                "matches": [h.to_dict(summary_only=False) for h in hits],
            }
        elif name == "record_learning":
            target_kb = args.get("kb", "learnings")
            check_kb_write(target_kb)
            if not args.get("force"):
                duplicates = self.store.find_similar_documents(
                    args["title"], args["body"], doc_type=DocumentType.LEARNING.value
                )
                if duplicates:
                    result = {
                        "duplicateDetected": True,
                        "message": "Já existe um aprendizado parecido na Alexandria. Revise os candidatos ou chame com force=true.",
                        "candidates": duplicates,
                    }
                    return {"content": [{"type": "text", "text": json.dumps(result, indent=2, ensure_ascii=False)}]}
            doc = KnowledgeDocument(
                id="",
                kb=target_kb,
                type=DocumentType.LEARNING.value,
                subtype=args.get("subtype", "pattern"),
                title=args["title"],
                body=args["body"],
                scope=Scope.PROJECT.value if args.get("project") else Scope.GLOBAL.value,
                project=args.get("project"),
                status=DocumentStatus.DRAFT.value,
                tags=list(args.get("tags", [])),
            )
            saved = self.store.save_document(doc)
            result = {"saved": saved.to_dict(summary_only=True)}
        elif name == "record_faq":
            target_kb = args.get("kb", "faqs")
            check_kb_write(target_kb)
            if not args.get("force"):
                duplicates = self.store.find_similar_documents(
                    args["title"], args["answer"], doc_type=DocumentType.FAQ.value
                )
                if duplicates:
                    result = {
                        "duplicateDetected": True,
                        "message": "Já existe uma dúvida parecida na base de FAQs. Revise os candidatos ou chame com force=true.",
                        "candidates": duplicates,
                    }
                    return {"content": [{"type": "text", "text": json.dumps(result, indent=2, ensure_ascii=False)}]}
            doc = KnowledgeDocument(
                id="",
                kb=target_kb,
                type=DocumentType.FAQ.value,
                subtype="qa",
                title=args["title"],
                body=args["answer"],
                questions=list(args.get("questions", [])),
                status=DocumentStatus.DRAFT.value,
                tags=list(args.get("tags", [])),
            )
            saved = self.store.save_document(doc)
            result = {"saved": saved.to_dict(summary_only=True)}
        elif name == "list_projects":
            projects = self.store.list_projects()
            if token:
                projects = [
                    p for p in projects if any(token.allows_kb(kb_slug) for kb_slug in p.mounted_kbs)
                ]
            result = {"projects": [p.to_dict() for p in projects]}
        elif name == "create_project_space":
            if token and not token.allows_write():
                raise PermissionError(f"Token '{token.name}' possui apenas permissão de leitura.")
            result = self.store.create_project_space(
                args["project"],
                args["name"],
                description=str(args.get("description", "")),
                stack=list(args.get("stack", [])),
                extra_kbs=list(args.get("extra_kbs", [])),
            )
        elif name == "create_knowledge_base":
            if token and not token.allows_write():
                raise PermissionError(f"Token '{token.name}' possui apenas permissão de leitura.")
            slug = str(args["slug"]).strip().lower()
            kb = self.store.register_kb(
                KnowledgeBase(
                    slug=slug,
                    name=str(args["name"]).strip(),
                    path=f"knowledge-bases/{slug}",
                    kind=str(args.get("kind", KnowledgeBaseKind.MIXED.value)),
                    description=str(args.get("description", "")),
                    scope=str(args.get("scope", Scope.GLOBAL.value)),
                )
            )
            result = {"knowledgeBase": kb.to_dict()}
        elif name == "record_app_context":
            target_kb = args.get("kb", "context")
            check_kb_write(target_kb)
            doc = KnowledgeDocument(
                id="",
                kb=target_kb,
                type=DocumentType.APP_CONTEXT.value,
                subtype="note",
                title=args["title"],
                body=args["body"],
                scope=Scope.PROJECT.value if args.get("project") else Scope.GLOBAL.value,
                project=args.get("project"),
                status=DocumentStatus.DRAFT.value,
                tags=list(args.get("tags", [])),
            )
            saved = self.store.save_document(doc)
            result = {"saved": saved.to_dict(summary_only=True)}
        elif name == "save_reference_note":
            target_kb = args.get("kb", "context")
            check_kb_write(target_kb)
            doc = KnowledgeDocument(
                id="",
                kb=target_kb,
                type=DocumentType.REFERENCE.value,
                subtype="note",
                title=args["title"],
                body=args["body"],
                status=DocumentStatus.DRAFT.value,
                tags=list(args.get("tags", [])),
            )
            saved = self.store.save_document(doc)
            result = {"saved": saved.to_dict(summary_only=True)}
        elif name == "report_outcome":
            doc = self.store.get_document(args["id"])
            if doc:
                check_kb_read(doc.kb)
            result = self.store.report_outcome(args["id"], args["outcome"], note=str(args.get("note", "")))
        elif name == "promote_to_playbook":
            target_kb = args.get("kb", "playbooks")
            check_kb_write(target_kb)
            playbook = self.store.promote_to_playbook(
                list(args["source_ids"]),
                args["title"],
                kb=target_kb,
                project=args.get("project"),
            )
            result = {"playbook": playbook.to_dict(summary_only=True)}
        elif name == "propose_playbook_update":
            doc = self.store.get_document(args["id"])
            if doc:
                check_kb_write(doc.kb)
            result = {
                "proposal": self.store.propose_playbook_update(
                    args["id"],
                    args["proposed_body"],
                    reason=str(args.get("reason", "")),
                    proposed_title=args.get("proposed_title"),
                )
            }
        elif name == "sync_knowledge_bases":
            check_kb_read(args.get("kb"))
            result = self.store.sync_all(kb_slug=args.get("kb"))
        else:
            return {
                "isError": True,
                "content": [{"type": "text", "text": f"Tool desconhecida: {name}"}],
            }

        return {
            "content": [{"type": "text", "text": json.dumps(result, indent=2, ensure_ascii=False)}],
        }

    def handle_request(
        self, message: dict[str, Any], token: AccessToken | None = None
    ) -> dict[str, Any] | None:
        method = message.get("method")
        req_id = message.get("id")
        params = message.get("params") or {}

        # Notifications do not expect a response
        if req_id is None:
            return None

        try:
            if method == "initialize":
                result: Any = {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {
                        "tools": {"listChanged": False},
                        "resources": {"subscribe": False, "listChanged": False},
                        "prompts": {"listChanged": False},
                    },
                    "serverInfo": {
                        "name": "alexandria",
                        "title": "Alexandria by AuronForge",
                        "version": __version__,
                    },
                }
            elif method == "ping":
                result = {}
            elif method == "tools/list":
                result = {"tools": self.get_tools()}
            elif method == "tools/call":
                result = self._handle_tool_call(params["name"], params.get("arguments") or {}, token=token)
            elif method == "resources/list":
                resources = [
                    {
                        "uri": f"kb://{kb.slug}",
                        "name": kb.name,
                        "description": kb.description,
                        "mimeType": "application/json",
                    }
                    for kb in self.store.list_kbs()
                    if not token or token.allows_kb(kb.slug)
                ]
                result = {"resources": resources}
            elif method == "resources/read":
                uri = str(params.get("uri", ""))
                if uri.startswith("kb://"):
                    slug = uri[len("kb://") :]
                    hits = self.store.search("", kb=slug, limit=50)
                    payload = [h.document.to_dict(summary_only=True) for h in hits]
                    text = json.dumps(payload, indent=2, ensure_ascii=False)
                elif uri.startswith("project://") and uri.endswith("/briefing"):
                    proj_id = uri[len("project://") : -len("/briefing")]
                    briefing = self.store.get_project_briefing(proj_id)
                    text = json.dumps(briefing, indent=2, ensure_ascii=False)
                elif uri.startswith("playbook://") or uri.startswith("memory://") or uri.startswith("faq://"):
                    doc_id = uri.split("://", 1)[1]
                    doc = self.store.get_document(doc_id)
                    text = json.dumps(doc.to_dict(summary_only=False), indent=2, ensure_ascii=False) if doc else "{}"
                else:
                    text = "{}"
                result = {"contents": [{"uri": uri, "mimeType": "application/json", "text": text}]}
            elif method == "prompts/list":
                result = {"prompts": self.get_prompts()}
            elif method == "prompts/get":
                prompt_name = params.get("name")
                p_args = params.get("arguments") or {}
                if prompt_name == "start-task-with-context":
                    text = (
                        f"Antes de executar '{p_args.get('task', '')}' no projeto '{p_args.get('project', '')}', "
                        "chame `get_project_briefing` e `search_knowledge` na Alexandria para aplicar playbooks e evitar erros já conhecidos."
                    )
                elif prompt_name == "capture-retrospective":
                    text = (
                        "Revise o que foi resolvido nesta sessão e chame `record_learning` (ou `record_faq`) "
                        "na Alexandria para registrar decisões, bugs resolvidos e padrões reutilizáveis."
                    )
                else:
                    text = (
                        f"Responda à dúvida '{p_args.get('question', '')}' consultando `answer_faq` e `search_knowledge` na Alexandria."
                    )
                result = {
                    "messages": [{"role": "user", "content": {"type": "text", "text": text}}],
                }
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Method not found: {method}"},
                }

            return {"jsonrpc": "2.0", "id": req_id, "result": result}

        except SecretDetectedError as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "isError": True,
                    "content": [{"type": "text", "text": str(exc)}],
                },
            }
        except Exception as exc:  # noqa: BLE001
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32000, "message": str(exc)},
            }

    def run_stdio(self) -> None:
        sys.stderr.write(f"[alexandria-mcp] started (workspace={self.store.workspace_dir})\n")
        sys.stderr.flush()
        for raw_line in sys.stdin:
            line = raw_line.strip()
            if not line:
                continue
            try:
                message = json.loads(line)
            except json.JSONDecodeError as exc:
                err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
                sys.stdout.write(json.dumps(err) + "\n")
                sys.stdout.flush()
                continue
            response = self.handle_request(message)
            if response is not None:
                sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
                sys.stdout.flush()
