from __future__ import annotations

from contextlib import contextmanager
import difflib
import fnmatch
import json
import re
import secrets
import sqlite3
import zipfile
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from alexandria_core.domain.models import (
    DocumentStatus,
    DocumentType,
    KnowledgeBase,
    KnowledgeBaseKind,
    KnowledgeDocument,
    ProjectConfig,
    Scope,
    SearchHit,
    utc_now_iso,
)
from alexandria_core.obsidian.parser import (
    extract_inline_tags,
    extract_title,
    extract_wikilinks,
    parse_frontmatter,
    serialize_obsidian_markdown,
)
from alexandria_core.security.auth import AccessToken, generate_token, hash_token
from alexandria_core.security.secret_scanner import assert_no_secrets, scan_secrets
from alexandria_core.storage.interfaces import EmbeddingProvider, KnowledgeStore

SLUG_CLEAN_RE = re.compile(r"[^a-z0-9]+")
STATUS_WEIGHTS = {
    DocumentStatus.CANONICAL.value: 1.35,
    DocumentStatus.VALIDATED.value: 1.15,
    DocumentStatus.DRAFT.value: 0.90,
    DocumentStatus.DEPRECATED.value: 0.25,
}
DEFAULT_KB_TYPE_MAP = {
    KnowledgeBaseKind.PLAYBOOKS.value: DocumentType.PLAYBOOK.value,
    KnowledgeBaseKind.LEARNINGS.value: DocumentType.LEARNING.value,
    KnowledgeBaseKind.FAQ.value: DocumentType.FAQ.value,
    KnowledgeBaseKind.OBSIDIAN.value: DocumentType.REFERENCE.value,
    KnowledgeBaseKind.CONTEXT.value: DocumentType.APP_CONTEXT.value,
    KnowledgeBaseKind.MIXED.value: DocumentType.REFERENCE.value,
}


def slugify(text: str) -> str:
    slug = SLUG_CLEAN_RE.sub("-", text.lower()).strip("-")
    return slug or "untitled"


class LocalKnowledgeStore(KnowledgeStore):
    """Local-First, Obsidian-Native store backed by Markdown files + SQLite FTS5."""

    def __init__(
        self,
        workspace_dir: str | Path,
        embedding_provider: EmbeddingProvider | None = None,
    ) -> None:
        self.workspace_dir = Path(workspace_dir).resolve()
        self.config_path = self.workspace_dir / "alexandria.json"
        self.meta_dir = self.workspace_dir / ".alexandria"
        self.db_path = self.meta_dir / "index.db"
        self.kbs_dir = self.workspace_dir / "knowledge-bases"
        self.embedding_provider = embedding_provider  # Future Wave 2 hook

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        self.meta_dir.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    id TEXT PRIMARY KEY,
                    kb TEXT NOT NULL,
                    type TEXT NOT NULL,
                    subtype TEXT,
                    title TEXT NOT NULL,
                    scope TEXT NOT NULL,
                    project TEXT,
                    status TEXT NOT NULL,
                    version INTEGER NOT NULL,
                    tags_json TEXT NOT NULL,
                    triggers_json TEXT NOT NULL,
                    questions_json TEXT NOT NULL,
                    wikilinks_json TEXT NOT NULL,
                    body TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE VIRTUAL TABLE IF NOT EXISTS documents_fts USING fts5(
                    id UNINDEXED,
                    title,
                    tags,
                    triggers,
                    questions,
                    body,
                    tokenize='unicode61'
                );

                CREATE TABLE IF NOT EXISTS wikilinks (
                    source_id TEXT NOT NULL,
                    target_title TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS query_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    query TEXT NOT NULL,
                    kb TEXT,
                    project TEXT,
                    hit_count INTEGER NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS feedback_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    doc_id TEXT NOT NULL,
                    outcome TEXT NOT NULL,
                    note TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS access_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    doc_id TEXT NOT NULL,
                    kb TEXT NOT NULL,
                    channel TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS playbook_proposals (
                    id TEXT PRIMARY KEY,
                    doc_id TEXT NOT NULL,
                    proposed_title TEXT NOT NULL,
                    proposed_body TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )
            # Non-breaking schema evolution for existing local SQLite indexes
            cols = {r["name"] for r in conn.execute("PRAGMA table_info(documents)").fetchall()}
            if "deprecated_reason" not in cols:
                conn.execute("ALTER TABLE documents ADD COLUMN deprecated_reason TEXT")
            if "superseded_by" not in cols:
                conn.execute("ALTER TABLE documents ADD COLUMN superseded_by TEXT")
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _load_config(self) -> dict[str, Any]:
        if not self.config_path.exists():
            return {"version": 1, "name": "Alexandria Workspace", "knowledgeBases": [], "projects": []}
        return json.loads(self.config_path.read_text(encoding="utf-8"))

    def _save_config(self, config: dict[str, Any]) -> None:
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        self.config_path.write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    def _resolve_kb_path(self, kb: KnowledgeBase) -> Path:
        candidate = Path(kb.path)
        return candidate if candidate.is_absolute() else (self.workspace_dir / candidate).resolve()

    def init_workspace(self) -> dict[str, Any]:
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        self.meta_dir.mkdir(parents=True, exist_ok=True)
        self.kbs_dir.mkdir(parents=True, exist_ok=True)

        default_kbs = [
            KnowledgeBase(
                slug="playbooks",
                name="Playbooks",
                path="knowledge-bases/playbooks",
                kind=KnowledgeBaseKind.PLAYBOOKS.value,
                description="Procedimentos vivos, checklists e receitas arquiteturais.",
            ),
            KnowledgeBase(
                slug="learnings",
                name="Notas de Aprendizado",
                path="knowledge-bases/learnings",
                kind=KnowledgeBaseKind.LEARNINGS.value,
                description="ADRs, bugs resolvidos, padrões, antipadrões e gotchas.",
            ),
            KnowledgeBase(
                slug="context",
                name="Contextos de Aplicações",
                path="knowledge-bases/context",
                kind=KnowledgeBaseKind.CONTEXT.value,
                description="Arquitetura, regras de negócio, integrações e contextos de aplicações para IAs.",
            ),
            KnowledgeBase(
                slug="faqs",
                name="Dúvidas do Usuário (FAQ)",
                path="knowledge-bases/faqs",
                kind=KnowledgeBaseKind.FAQ.value,
                description="Perguntas frequentes e respostas canônicas.",
            ),
        ]

        config = self._load_config()
        existing_slugs = {kb["slug"] for kb in config.get("knowledgeBases", [])}
        for kb in default_kbs:
            self._resolve_kb_path(kb).mkdir(parents=True, exist_ok=True)
            if kb.slug not in existing_slugs:
                config.setdefault("knowledgeBases", []).append(kb.to_dict())

        self._save_config(config)

        # Seed one starter playbook if playbooks KB is empty
        playbooks_dir = self.kbs_dir / "playbooks"
        if not any(playbooks_dir.rglob("*.md")):
            starter = KnowledgeDocument(
                id="playbooks/como-usar-a-alexandria",
                kb="playbooks",
                type=DocumentType.PLAYBOOK.value,
                subtype="checklist",
                title="Como Usar a Alexandria nos Projetos",
                scope=Scope.GLOBAL.value,
                status=DocumentStatus.CANONICAL.value,
                tags=["alexandria", "onboarding", "mcp"],
                triggers=["novo projeto", "consultar contexto", "registrar aprendizado"],
                body=(
                    "## Objetivo\n"
                    "Garantir que agentes e humanos consultem playbooks e aprendizados antes de executar tarefas.\n\n"
                    "## Passos\n"
                    "1. Consultar `get_project_briefing` ou `search_knowledge` antes de iniciar uma tarefa.\n"
                    "2. Seguir os playbooks canônicos aplicáveis.\n"
                    "3. Ao resolver um bug relevante ou tomar uma decisão arquitetural, chamar `record_learning`.\n"
                ),
            )
            self.save_document(starter)

        sync_stats = self.sync_all()
        return {
            "workspace": str(self.workspace_dir),
            "knowledgeBases": [kb.to_dict() for kb in self.list_kbs()],
            "sync": sync_stats,
        }

    def list_kbs(self) -> list[KnowledgeBase]:
        config = self._load_config()
        return [KnowledgeBase.from_dict(item) for item in config.get("knowledgeBases", [])]

    def get_kb(self, slug: str) -> KnowledgeBase | None:
        for kb in self.list_kbs():
            if kb.slug == slug:
                return kb
        return None

    def register_kb(self, kb: KnowledgeBase) -> KnowledgeBase:
        config = self._load_config()
        kb_path = self._resolve_kb_path(kb)
        if not kb.read_only:
            kb_path.mkdir(parents=True, exist_ok=True)
        kbs = [item for item in config.get("knowledgeBases", []) if item["slug"] != kb.slug]
        kbs.append(kb.to_dict())
        config["knowledgeBases"] = kbs
        self._save_config(config)
        return kb

    def remove_kb(self, slug: str) -> bool:
        """Unregister a KB and clear its SQLite index entries without touching files on disk."""
        config = self._load_config()
        before = len(config.get("knowledgeBases", []))
        config["knowledgeBases"] = [item for item in config.get("knowledgeBases", []) if item["slug"] != slug]
        if len(config["knowledgeBases"]) == before:
            return False
        for proj in config.get("projects", []):
            proj["mountedKbs"] = [k for k in proj.get("mountedKbs", []) if k != slug]
        self._save_config(config)
        with self._connect() as conn:
            old_ids = [r["id"] for r in conn.execute("SELECT id FROM documents WHERE kb = ?", (slug,)).fetchall()]
            for old_id in old_ids:
                conn.execute("DELETE FROM documents_fts WHERE id = ?", (old_id,))
                conn.execute("DELETE FROM wikilinks WHERE source_id = ?", (old_id,))
            conn.execute("DELETE FROM documents WHERE kb = ?", (slug,))
        return True

    def list_projects(self) -> list[ProjectConfig]:
        config = self._load_config()
        return [ProjectConfig.from_dict(item) for item in config.get("projects", [])]

    def get_project(self, project_id: str) -> ProjectConfig | None:
        for project in self.list_projects():
            if project.id == project_id:
                return project
        return None

    def mount_project(self, project: ProjectConfig) -> ProjectConfig:
        config = self._load_config()
        projects = [item for item in config.get("projects", []) if item["id"] != project.id]
        projects.append(project.to_dict())
        config["projects"] = projects
        self._save_config(config)
        return project

    def create_project_space(
        self,
        project_id: str,
        name: str,
        *,
        description: str = "",
        stack: list[str] | None = None,
        extra_kbs: list[str] | None = None,
    ) -> dict[str, Any]:
        """Create a dedicated Project Space with its own KB in knowledge-bases/projects/<id>."""
        pid = slugify(project_id)
        kb = self.register_kb(
            KnowledgeBase(
                slug=pid,
                name=f"Espaço · {name.strip() or pid}",
                path=f"knowledge-bases/projects/{pid}",
                kind=KnowledgeBaseKind.CONTEXT.value,
                description=description.strip() or f"Base de conhecimento dedicada ao projeto {name.strip() or pid}.",
                scope=Scope.PROJECT.value,
                read_only=False,
                tags=list(stack or []),
            )
        )
        mounted = list(dict.fromkeys([pid, "playbooks", "learnings", *(extra_kbs or [])]))
        project = self.mount_project(
            ProjectConfig(
                id=pid,
                name=name.strip() or pid,
                mounted_kbs=mounted,
                stack=list(stack or []),
            )
        )
        return {"project": project.to_dict(), "knowledgeBase": kb.to_dict()}

    def _index_document(self, conn: sqlite3.Connection, doc: KnowledgeDocument) -> None:
        conn.execute(
            """
            INSERT OR REPLACE INTO documents (
                id, kb, type, subtype, title, scope, project, status, version,
                tags_json, triggers_json, questions_json, wikilinks_json,
                body, file_path, updated_at, deprecated_reason, superseded_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                doc.id,
                doc.kb,
                doc.type,
                doc.subtype,
                doc.title,
                doc.scope,
                doc.project,
                doc.status,
                doc.version,
                json.dumps(doc.tags, ensure_ascii=False),
                json.dumps(doc.triggers, ensure_ascii=False),
                json.dumps(doc.questions, ensure_ascii=False),
                json.dumps(doc.wikilinks, ensure_ascii=False),
                doc.body,
                doc.file_path,
                doc.updated_at,
                doc.deprecated_reason,
                doc.superseded_by,
            ),
        )
        conn.execute("DELETE FROM documents_fts WHERE id = ?", (doc.id,))
        conn.execute(
            """
            INSERT INTO documents_fts (id, title, tags, triggers, questions, body)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                doc.id,
                doc.title,
                " ".join(doc.tags),
                " ".join(doc.triggers),
                " ".join(doc.questions),
                doc.body,
            ),
        )
        conn.execute("DELETE FROM wikilinks WHERE source_id = ?", (doc.id,))
        for link in doc.wikilinks:
            conn.execute(
                "INSERT INTO wikilinks (source_id, target_title) VALUES (?, ?)",
                (doc.id, link),
            )

    def _row_to_doc(self, row: sqlite3.Row) -> KnowledgeDocument:
        return KnowledgeDocument(
            id=row["id"],
            kb=row["kb"],
            type=row["type"],
            subtype=row["subtype"],
            title=row["title"],
            scope=row["scope"],
            project=row["project"],
            status=row["status"],
            version=row["version"],
            tags=json.loads(row["tags_json"]),
            triggers=json.loads(row["triggers_json"]),
            questions=json.loads(row["questions_json"]),
            wikilinks=json.loads(row["wikilinks_json"]),
            body=row["body"],
            file_path=row["file_path"],
            updated_at=row["updated_at"],
            deprecated_reason=row["deprecated_reason"] if "deprecated_reason" in row.keys() else None,
            superseded_by=row["superseded_by"] if "superseded_by" in row.keys() else None,
        )

    def _load_ignore_patterns(self, kb_path: Path) -> list[str]:
        patterns: list[str] = []
        for candidate in (self.workspace_dir / ".alexandriaignore", kb_path / ".alexandriaignore"):
            if candidate.exists():
                for line in candidate.read_text(encoding="utf-8", errors="replace").splitlines():
                    stripped = line.strip()
                    if stripped and not stripped.startswith("#"):
                        patterns.append(stripped)
        return patterns

    def _is_ignored(self, rel_posix: str, patterns: list[str]) -> bool:
        filename = rel_posix.rsplit("/", 1)[-1]
        for pat in patterns:
            if fnmatch.fnmatch(rel_posix, pat) or fnmatch.fnmatch(filename, pat):
                return True
            if pat.endswith("/") and (rel_posix.startswith(pat) or f"/{pat}" in f"/{rel_posix}"):
                return True
        return False

    def sync_all(self, kb_slug: str | None = None) -> dict[str, Any]:
        kbs = [kb for kb in self.list_kbs() if kb_slug is None or kb.slug == kb_slug]
        indexed = 0
        skipped_secrets: list[dict[str, Any]] = []
        missing_kbs: list[str] = []

        with self._connect() as conn:
            for kb in kbs:
                kb_path = self._resolve_kb_path(kb)
                if not kb_path.exists():
                    missing_kbs.append(kb.slug)
                    continue

                # Clear stale entries for this KB before re-indexing
                old_ids = [
                    r["id"]
                    for r in conn.execute("SELECT id FROM documents WHERE kb = ?", (kb.slug,)).fetchall()
                ]
                for old_id in old_ids:
                    conn.execute("DELETE FROM documents_fts WHERE id = ?", (old_id,))
                    conn.execute("DELETE FROM wikilinks WHERE source_id = ?", (old_id,))
                conn.execute("DELETE FROM documents WHERE kb = ?", (kb.slug,))

                ignored_folders = {f.strip().lower() for f in kb.ignore_folders if f.strip()}
                ignore_patterns = self._load_ignore_patterns(kb_path)
                for md_file in sorted(kb_path.rglob("*.md")):
                    rel_path = md_file.relative_to(kb_path)
                    rel_parts = rel_path.parts
                    if any(part.startswith(".") or part.lower() in ignored_folders for part in rel_parts[:-1]):
                        continue
                    if md_file.name.startswith("."):
                        continue
                    if ignore_patterns and self._is_ignored(rel_path.as_posix(), ignore_patterns):
                        continue
                    raw_text = md_file.read_text(encoding="utf-8", errors="replace")
                    findings = scan_secrets(raw_text)
                    if findings:
                        skipped_secrets.append(
                            {
                                "file": str(md_file),
                                "rules": sorted({f.rule for f in findings}),
                            }
                        )
                        continue

                    fm, body = parse_frontmatter(raw_text)
                    rel_stem = md_file.relative_to(kb_path).with_suffix("").as_posix()
                    doc_id = str(fm.get("id") or f"{kb.slug}/{slugify(rel_stem)}")
                    title = extract_title(fm, body, fallback=md_file.stem)
                    doc_type = str(fm.get("type") or DEFAULT_KB_TYPE_MAP.get(kb.kind, DocumentType.REFERENCE.value))
                    fm_tags = fm.get("tags") or []
                    if isinstance(fm_tags, str):
                        fm_tags = [fm_tags]
                    merged_tags = list(dict.fromkeys([str(t).lower() for t in fm_tags] + extract_inline_tags(body)))
                    triggers = fm.get("triggers") or []
                    if isinstance(triggers, str):
                        triggers = [triggers]
                    questions = fm.get("questions") or []
                    if isinstance(questions, str):
                        questions = [questions]
                    wikilinks = extract_wikilinks(body)

                    doc = KnowledgeDocument(
                        id=doc_id,
                        kb=kb.slug,
                        type=doc_type,
                        subtype=fm.get("subtype"),
                        title=title,
                        scope=str(fm.get("scope") or kb.scope),
                        project=fm.get("project"),
                        status=str(fm.get("status") or DocumentStatus.VALIDATED.value),
                        version=int(fm.get("version") or 1),
                        tags=merged_tags,
                        triggers=[str(t) for t in triggers],
                        questions=[str(q) for q in questions],
                        wikilinks=wikilinks,
                        body=body.strip(),
                        file_path=str(md_file),
                        updated_at=str(fm.get("updated_at") or utc_now_iso()),
                        deprecated_reason=str(fm["deprecated_reason"]) if fm.get("deprecated_reason") else None,
                        superseded_by=str(fm["superseded_by"]) if fm.get("superseded_by") else None,
                    )
                    self._index_document(conn, doc)
                    indexed += 1

        return {
            "indexed": indexed,
            "kbsSynced": [kb.slug for kb in kbs if kb.slug not in missing_kbs],
            "missingKbs": missing_kbs,
            "skippedForSecrets": skipped_secrets,
        }

    def _build_fts_query(self, query: str) -> str:
        tokens = re.findall(r"[A-Za-z0-9_À-ÿ]+", query)
        if not tokens:
            return ""
        return " OR ".join(f'"{t}"*' for t in tokens)

    def search(
        self,
        query: str,
        *,
        kb: str | None = None,
        project: str | None = None,
        doc_type: str | None = None,
        include_deprecated: bool = False,
        include_linked: bool = False,
        limit: int = 8,
    ) -> list[SearchHit]:
        fts_query = self._build_fts_query(query)
        project_cfg = self.get_project(project) if project else None
        mounted_kbs = set(project_cfg.mounted_kbs) if project_cfg else set()

        with self._connect() as conn:
            if fts_query:
                rows = conn.execute(
                    """
                    SELECT d.*, bm25(documents_fts) AS raw_rank
                    FROM documents_fts
                    JOIN documents d ON d.id = documents_fts.id
                    WHERE documents_fts MATCH ?
                    ORDER BY raw_rank ASC
                    LIMIT ?
                    """,
                    (fts_query, max(limit * 4, 20)),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT *, -1.0 AS raw_rank FROM documents ORDER BY updated_at DESC LIMIT ?",
                    (max(limit * 4, 20),),
                ).fetchall()

            hits: list[SearchHit] = []
            for row in rows:
                doc = self._row_to_doc(row)
                if kb and doc.kb != kb:
                    continue
                if doc_type and doc.type != doc_type:
                    continue
                if not include_deprecated and doc.status == DocumentStatus.DEPRECATED.value:
                    continue

                base_score = max(0.1, 1.0 / (1.0 + abs(float(row["raw_rank"]))))
                weight = STATUS_WEIGHTS.get(doc.status, 1.0)
                if project and doc.project == project:
                    weight *= 1.5
                elif mounted_kbs and doc.kb in mounted_kbs:
                    weight *= 1.25
                elif doc.scope == Scope.GLOBAL.value:
                    weight *= 1.0

                linked_titles: list[str] = []
                backlinks: list[dict[str, str]] = []
                if include_linked:
                    if doc.wikilinks:
                        linked_titles = doc.wikilinks[:5]
                    bl_rows = conn.execute(
                        """
                        SELECT d.id, d.title FROM wikilinks w
                        JOIN documents d ON d.id = w.source_id
                        WHERE lower(w.target_title) = lower(?) AND d.id != ?
                        LIMIT 5
                        """,
                        (doc.title, doc.id),
                    ).fetchall()
                    backlinks = [{"id": r["id"], "title": r["title"]} for r in bl_rows]

                fb_counts = self._get_feedback_counts(conn, doc.id)
                # Contextual boost/penalty from real usage feedback
                net_feedback = fb_counts["helpful"] - (fb_counts["failed"] * 2 + fb_counts["outdated"])
                if net_feedback > 0:
                    weight *= 1.0 + min(0.35, net_feedback * 0.07)
                elif net_feedback < 0:
                    weight *= max(0.4, 1.0 + net_feedback * 0.12)

                hits.append(
                    SearchHit(
                        document=doc,
                        score=base_score * weight,
                        matched_via="bm25",
                        linked_titles=linked_titles,
                        backlinks=backlinks,
                        feedback=fb_counts,
                    )
                )

            hits.sort(key=lambda h: h.score, reverse=True)
            final_hits = hits[:limit]

            conn.execute(
                "INSERT INTO query_logs (query, kb, project, hit_count, created_at) VALUES (?, ?, ?, ?, ?)",
                (query, kb, project, len(final_hits), utc_now_iso()),
            )
            return final_hits

    def get_document(self, doc_id: str, *, log_channel: str | None = None) -> KnowledgeDocument | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()
            if not row:
                row = conn.execute(
                    "SELECT * FROM documents WHERE lower(title) = lower(?) LIMIT 1",
                    (doc_id,),
                ).fetchone()
            if not row:
                return None
            doc = self._row_to_doc(row)
            if log_channel:
                conn.execute(
                    "INSERT INTO access_logs (doc_id, kb, channel, created_at) VALUES (?, ?, ?, ?)",
                    (doc.id, doc.kb, log_channel, utc_now_iso()),
                )
            return doc

    def update_document(
        self,
        doc_id: str,
        *,
        title: str | None = None,
        body: str | None = None,
        tags: list[str] | None = None,
        status: str | None = None,
    ) -> KnowledgeDocument:
        doc = self.get_document(doc_id)
        if not doc:
            raise ValueError(f"Documento '{doc_id}' não encontrado.")
        if title is not None and title.strip():
            doc.title = title.strip()
        if body is not None:
            doc.body = body.strip()
        if tags is not None:
            doc.tags = tags
        if status is not None:
            valid = {s.value for s in DocumentStatus}
            if status not in valid:
                raise ValueError(f"Status inválido '{status}'.")
            doc.status = status
        doc.version += 1
        return self.save_document(doc)

    # --- Token Management (Wave 3: Streamable HTTP scoped by KB) ---

    def list_tokens(self) -> list[AccessToken]:
        config = self._load_config()
        return [AccessToken.from_dict(item) for item in config.get("apiTokens", [])]

    def create_token(
        self,
        name: str,
        allowed_kbs: list[str] | None = None,
        permissions: list[str] | None = None,
    ) -> dict[str, Any]:
        raw, token = generate_token(name=name, allowed_kbs=allowed_kbs, permissions=permissions)
        config = self._load_config()
        config.setdefault("apiTokens", []).append(token.to_storage_dict())
        self._save_config(config)
        return {"token": raw, "meta": token.to_public_dict()}

    def revoke_token(self, token_id: str) -> bool:
        config = self._load_config()
        before = len(config.get("apiTokens", []))
        config["apiTokens"] = [t for t in config.get("apiTokens", []) if t.get("id") != token_id]
        if len(config["apiTokens"]) == before:
            return False
        self._save_config(config)
        return True

    def verify_bearer_token(self, raw_token: str) -> AccessToken | None:
        digest = hash_token(raw_token)
        for token in self.list_tokens():
            if token.token_hash == digest:
                return token
        return None

    # --- Telemetry & Analytics (Wave 3) ---

    def analytics(self) -> dict[str, Any]:
        with self._connect() as conn:
            total_docs = int(conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0])
            by_kb = [
                {"kb": r["kb"], "count": int(r["cnt"])}
                for r in conn.execute("SELECT kb, COUNT(*) AS cnt FROM documents GROUP BY kb ORDER BY cnt DESC").fetchall()
            ]
            by_type = [
                {"type": r["type"], "count": int(r["cnt"])}
                for r in conn.execute("SELECT type, COUNT(*) AS cnt FROM documents GROUP BY type ORDER BY cnt DESC").fetchall()
            ]
            by_status = [
                {"status": r["status"], "count": int(r["cnt"])}
                for r in conn.execute("SELECT status, COUNT(*) AS cnt FROM documents GROUP BY status ORDER BY cnt DESC").fetchall()
            ]
            total_queries = int(conn.execute("SELECT COUNT(*) FROM query_logs").fetchone()[0])
            zero_queries = int(conn.execute("SELECT COUNT(*) FROM query_logs WHERE hit_count = 0").fetchone()[0])
            top_hits = [
                {"id": r["doc_id"], "title": r["title"], "kb": r["kb"], "type": r["type"], "hits": int(r["hits"])}
                for r in conn.execute(
                    """
                    SELECT a.doc_id, d.title, d.kb, d.type, COUNT(*) AS hits
                    FROM access_logs a
                    JOIN documents d ON d.id = a.doc_id
                    GROUP BY a.doc_id
                    ORDER BY hits DESC
                    LIMIT 8
                    """
                ).fetchall()
            ]
        hit_rate = round(((total_queries - zero_queries) / total_queries) * 100, 1) if total_queries else 100.0
        return {
            "totalDocuments": total_docs,
            "byKb": by_kb,
            "byType": by_type,
            "byStatus": by_status,
            "queries": {
                "total": total_queries,
                "zeroResult": zero_queries,
                "resolutionRatePct": hit_rate,
            },
            "topHits": top_hits,
        }

    def save_document(self, doc: KnowledgeDocument) -> KnowledgeDocument:
        assert_no_secrets(f"{doc.title}\n{doc.body}")
        kb = self.get_kb(doc.kb)
        if not kb:
            raise ValueError(f"Knowledge Base '{doc.kb}' not found. Register it first.")
        if kb.read_only:
            raise PermissionError(f"Knowledge Base '{doc.kb}' is read-only.")

        kb_path = self._resolve_kb_path(kb)
        kb_path.mkdir(parents=True, exist_ok=True)

        if not doc.id:
            doc.id = f"{kb.slug}/{slugify(doc.title)}"
        doc.updated_at = utc_now_iso()
        doc.wikilinks = extract_wikilinks(doc.body)
        doc.tags = list(dict.fromkeys([t.lower() for t in doc.tags] + extract_inline_tags(doc.body)))

        if doc.file_path:
            target_file = Path(doc.file_path)
        else:
            filename = f"{slugify(doc.title)}.md"
            base_dir = kb_path / kb.inbox_folder if kb.inbox_folder else kb_path
            target_file = base_dir / filename
            doc.file_path = str(target_file)

        markdown = serialize_obsidian_markdown(doc)
        target_file.parent.mkdir(parents=True, exist_ok=True)
        target_file.write_text(markdown, encoding="utf-8")

        with self._connect() as conn:
            self._index_document(conn, doc)
        return doc

    def update_status(
        self,
        doc_id: str,
        new_status: str,
        *,
        reason: str | None = None,
        superseded_by: str | None = None,
    ) -> KnowledgeDocument:
        valid = {s.value for s in DocumentStatus}
        if new_status not in valid:
            raise ValueError(f"Invalid status '{new_status}'. Expected one of {sorted(valid)}.")
        doc = self.get_document(doc_id)
        if not doc:
            raise ValueError(f"Document '{doc_id}' not found.")
        doc.status = new_status
        if new_status == DocumentStatus.DEPRECATED.value:
            doc.deprecated_reason = reason.strip() if reason else doc.deprecated_reason
            doc.superseded_by = superseded_by.strip() if superseded_by else doc.superseded_by
        else:
            doc.deprecated_reason = None
            doc.superseded_by = None
        doc.version += 1
        return self.save_document(doc)

    # --- Playbook Update Proposals with Diff (US2.3 / US5.2) ---

    def propose_playbook_update(
        self,
        doc_id: str,
        proposed_body: str,
        *,
        reason: str = "",
        proposed_title: str | None = None,
    ) -> dict[str, Any]:
        doc = self.get_document(doc_id)
        if not doc:
            raise ValueError(f"Documento '{doc_id}' não encontrado.")
        final_title = (proposed_title or doc.title).strip()
        assert_no_secrets(f"{final_title}\n{proposed_body}")
        prop_id = f"prop_{secrets.token_hex(4)}"
        created_at = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO playbook_proposals (id, doc_id, proposed_title, proposed_body, reason, status, created_at)
                VALUES (?, ?, ?, ?, ?, 'pending', ?)
                """,
                (prop_id, doc.id, final_title, proposed_body.strip(), reason.strip(), created_at),
            )
        diff_text = "".join(
            difflib.unified_diff(
                doc.body.splitlines(keepends=True),
                proposed_body.strip().splitlines(keepends=True),
                fromfile=f"atual (v{doc.version})",
                tofile=f"proposta ({prop_id})",
            )
        )
        return {
            "id": prop_id,
            "docId": doc.id,
            "currentTitle": doc.title,
            "proposedTitle": final_title,
            "reason": reason.strip(),
            "status": "pending",
            "diff": diff_text,
            "createdAt": created_at,
        }

    def list_proposals(self, status: str = "pending") -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM playbook_proposals WHERE status = ? ORDER BY created_at DESC",
                (status,),
            ).fetchall()
        out: list[dict[str, Any]] = []
        for r in rows:
            doc = self.get_document(r["doc_id"])
            current_body = doc.body if doc else ""
            current_version = doc.version if doc else 0
            diff_text = "".join(
                difflib.unified_diff(
                    current_body.splitlines(keepends=True),
                    r["proposed_body"].splitlines(keepends=True),
                    fromfile=f"atual (v{current_version})",
                    tofile=f"proposta ({r['id']})",
                )
            )
            out.append(
                {
                    "id": r["id"],
                    "docId": r["doc_id"],
                    "currentTitle": doc.title if doc else r["doc_id"],
                    "proposedTitle": r["proposed_title"],
                    "currentBody": current_body,
                    "proposedBody": r["proposed_body"],
                    "reason": r["reason"],
                    "status": r["status"],
                    "diff": diff_text,
                    "createdAt": r["created_at"],
                }
            )
        return out

    def resolve_proposal(self, proposal_id: str, decision: str) -> dict[str, Any]:
        if decision not in ("approved", "rejected"):
            raise ValueError("Decisão inválida. Use 'approved' ou 'rejected'.")
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM playbook_proposals WHERE id = ?", (proposal_id,)).fetchone()
            if not row:
                raise ValueError(f"Proposta '{proposal_id}' não encontrada.")
            conn.execute("UPDATE playbook_proposals SET status = ? WHERE id = ?", (decision, proposal_id))
        updated_doc = None
        if decision == "approved":
            updated_doc = self.update_document(
                row["doc_id"],
                title=row["proposed_title"],
                body=row["proposed_body"],
            ).to_dict(summary_only=True)
        return {"id": proposal_id, "decision": decision, "document": updated_doc}

    # --- Portable Export / Import Bundle (US5.1) ---

    def export_bundle(self, output_zip: str | Path, kb_slug: str | None = None) -> dict[str, Any]:
        out_path = Path(output_zip).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        kbs = [kb for kb in self.list_kbs() if kb_slug is None or kb.slug == kb_slug]
        exported_files = 0
        manifest = {"version": 1, "exportedAt": utc_now_iso(), "knowledgeBases": []}

        with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for kb in kbs:
                kb_path = self._resolve_kb_path(kb)
                if not kb_path.exists():
                    continue
                ignored_folders = {f.strip().lower() for f in kb.ignore_folders if f.strip()}
                ignore_patterns = self._load_ignore_patterns(kb_path)
                manifest["knowledgeBases"].append(
                    {
                        "slug": kb.slug,
                        "name": kb.name,
                        "kind": kb.kind,
                        "description": kb.description,
                        "scope": kb.scope,
                        "tags": kb.tags,
                    }
                )
                for md_file in sorted(kb_path.rglob("*.md")):
                    rel_path = md_file.relative_to(kb_path)
                    if any(part.startswith(".") or part.lower() in ignored_folders for part in rel_path.parts[:-1]):
                        continue
                    if ignore_patterns and self._is_ignored(rel_path.as_posix(), ignore_patterns):
                        continue
                    zf.write(md_file, arcname=f"knowledge-bases/{kb.slug}/{rel_path.as_posix()}")
                    exported_files += 1
            zf.writestr("alexandria-export.json", json.dumps(manifest, indent=2, ensure_ascii=False))

        return {"output": str(out_path), "knowledgeBases": len(manifest["knowledgeBases"]), "filesExported": exported_files}

    def import_bundle(self, input_zip: str | Path) -> dict[str, Any]:
        in_path = Path(input_zip).resolve()
        if not in_path.exists():
            raise FileNotFoundError(f"Pacote não encontrado: {in_path}")
        imported_files = 0
        imported_kbs: list[str] = []
        with zipfile.ZipFile(in_path, "r") as zf:
            manifest = json.loads(zf.read("alexandria-export.json").decode("utf-8"))
            for kb_meta in manifest.get("knowledgeBases", []):
                slug = kb_meta["slug"]
                if not self.get_kb(slug):
                    self.register_kb(
                        KnowledgeBase(
                            slug=slug,
                            name=kb_meta.get("name", slug),
                            path=f"knowledge-bases/{slug}",
                            kind=kb_meta.get("kind", KnowledgeBaseKind.MIXED.value),
                            description=kb_meta.get("description", ""),
                            scope=kb_meta.get("scope", Scope.GLOBAL.value),
                            tags=list(kb_meta.get("tags", [])),
                        )
                    )
                imported_kbs.append(slug)
            for member in zf.namelist():
                if not member.startswith("knowledge-bases/") or not member.endswith(".md"):
                    continue
                target = (self.workspace_dir / member).resolve()
                if not str(target).startswith(str(self.workspace_dir)):
                    continue
                content = zf.read(member).decode("utf-8", errors="replace")
                assert_no_secrets(content)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding="utf-8")
                imported_files += 1
        sync_stats = self.sync_all()
        return {"input": str(in_path), "importedKbs": imported_kbs, "filesImported": imported_files, "sync": sync_stats}

    def get_project_briefing(self, project_id: str, limit: int = 10) -> dict[str, Any]:
        project = self.get_project(project_id)
        mounted_kbs = project.mounted_kbs if project else [kb.slug for kb in self.list_kbs()]
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM documents
                WHERE status != ?
                ORDER BY
                    CASE WHEN project = ? THEN 0 ELSE 1 END,
                    CASE status
                        WHEN 'canonical' THEN 0
                        WHEN 'validated' THEN 1
                        ELSE 2
                    END,
                    updated_at DESC
                """,
                (DocumentStatus.DEPRECATED.value, project_id),
            ).fetchall()

        selected: list[KnowledgeDocument] = []
        for row in rows:
            doc = self._row_to_doc(row)
            if doc.project == project_id or doc.kb in mounted_kbs or doc.scope == Scope.GLOBAL.value:
                selected.append(doc)
            if len(selected) >= limit:
                break

        return {
            "project": project.to_dict() if project else {"id": project_id, "name": project_id, "mountedKbs": mounted_kbs},
            "totalItems": len(selected),
            "playbooks": [d.to_dict(summary_only=True) for d in selected if d.type == DocumentType.PLAYBOOK.value],
            "learnings": [d.to_dict(summary_only=True) for d in selected if d.type == DocumentType.LEARNING.value],
            "appContexts": [d.to_dict(summary_only=True) for d in selected if d.type == DocumentType.APP_CONTEXT.value],
            "references": [d.to_dict(summary_only=True) for d in selected if d.type == DocumentType.REFERENCE.value],
            "faqs": [d.to_dict(summary_only=True) for d in selected if d.type == DocumentType.FAQ.value],
        }

    def _get_feedback_counts(self, conn: sqlite3.Connection, doc_id: str) -> dict[str, int]:
        counts = {"helpful": 0, "failed": 0, "outdated": 0}
        rows = conn.execute(
            "SELECT outcome, COUNT(*) AS cnt FROM feedback_logs WHERE doc_id = ? GROUP BY outcome",
            (doc_id,),
        ).fetchall()
        for row in rows:
            if row["outcome"] in counts:
                counts[row["outcome"]] = int(row["cnt"])
        return counts

    def report_outcome(self, doc_id: str, outcome: str, note: str = "") -> dict[str, Any]:
        valid = {"helpful", "failed", "outdated"}
        if outcome not in valid:
            raise ValueError(f"Outcome inválido '{outcome}'. Use: {sorted(valid)}.")
        doc = self.get_document(doc_id)
        if not doc:
            raise ValueError(f"Documento '{doc_id}' não encontrado.")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO feedback_logs (doc_id, outcome, note, created_at) VALUES (?, ?, ?, ?)",
                (doc.id, outcome, note.strip(), utc_now_iso()),
            )
            counts = self._get_feedback_counts(conn, doc.id)
        needs_review = (counts["failed"] + counts["outdated"]) >= 2
        return {
            "docId": doc.id,
            "title": doc.title,
            "outcome": outcome,
            "feedback": counts,
            "needsReview": needs_review,
        }

    def find_similar_documents(
        self, title: str, body: str, *, doc_type: str | None = None, threshold: float = 0.42
    ) -> list[dict[str, Any]]:
        """Lexical Jaccard similarity for duplicate detection (Wave 2 hook before embeddings)."""
        tokens_new = set(re.findall(r"[a-z0-9à-ÿ]{3,}", f"{title} {body}".lower()))
        if not tokens_new:
            return []
        candidates: list[dict[str, Any]] = []
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, kb, type, title, status, body FROM documents WHERE status != ?",
                (DocumentStatus.DEPRECATED.value,),
            ).fetchall()
        for row in rows:
            if doc_type and row["type"] != doc_type:
                continue
            tokens_old = set(re.findall(r"[a-z0-9à-ÿ]{3,}", f"{row['title']} {row['body']}".lower()))
            if not tokens_old:
                continue
            intersection = len(tokens_new & tokens_old)
            union = len(tokens_new | tokens_old)
            sim = intersection / union if union else 0.0
            if sim >= threshold:
                candidates.append(
                    {
                        "id": row["id"],
                        "kb": row["kb"],
                        "type": row["type"],
                        "title": row["title"],
                        "status": row["status"],
                        "similarity": round(sim, 3),
                    }
                )
        candidates.sort(key=lambda c: c["similarity"], reverse=True)
        return candidates[:3]

    def promote_to_playbook(
        self,
        source_ids: list[str],
        title: str,
        *,
        kb: str = "playbooks",
        project: str | None = None,
    ) -> KnowledgeDocument:
        """Convert one or more learnings/FAQs into a draft Playbook linked via [[wikilinks]]."""
        sources: list[KnowledgeDocument] = []
        for sid in source_ids:
            doc = self.get_document(sid)
            if not doc:
                raise ValueError(f"Documento de origem '{sid}' não encontrado.")
            sources.append(doc)
        if not sources:
            raise ValueError("Informe ao menos um documento de origem para promover a Playbook.")

        tags = list(dict.fromkeys(tag for s in sources for tag in s.tags))
        links_md = "\n".join(f"- [[{s.title}]] (`{s.id}`)" for s in sources)
        steps_md = "\n\n".join(
            f"### {idx}. Baseado em: {s.title}\n{s.body.strip()}"
            for idx, s in enumerate(sources, start=1)
        )
        body = (
            "## Objetivo\n"
            f"Playbook consolidado a partir de aprendizados/dúvidas validados na Alexandria.\n\n"
            f"## Referências de Origem\n{links_md}\n\n"
            f"## Passos & Diretrizes\n{steps_md}\n"
        )
        playbook = KnowledgeDocument(
            id="",
            kb=kb,
            type=DocumentType.PLAYBOOK.value,
            subtype="runbook",
            title=title,
            scope=Scope.PROJECT.value if project else Scope.GLOBAL.value,
            project=project,
            status=DocumentStatus.DRAFT.value,
            tags=tags,
            triggers=[s.title for s in sources],
            body=body,
        )
        return self.save_document(playbook)

    def list_drafts(self, limit: int = 30) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM documents WHERE status = ? ORDER BY updated_at DESC LIMIT ?",
                (DocumentStatus.DRAFT.value, limit),
            ).fetchall()
            return [self._row_to_doc(r).to_dict(summary_only=False) for r in rows]

    def doctor(self) -> dict[str, Any]:
        kbs = self.list_kbs()
        missing_paths = [kb.slug for kb in kbs if not self._resolve_kb_path(kb).exists()]
        with self._connect() as conn:
            total_docs = conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
            draft_count = conn.execute(
                "SELECT COUNT(*) FROM documents WHERE status = ?", (DocumentStatus.DRAFT.value,)
            ).fetchone()[0]
            titles = {
                row["title"].lower()
                for row in conn.execute("SELECT title FROM documents").fetchall()
            }
            broken_links: list[dict[str, str]] = []
            for row in conn.execute("SELECT source_id, target_title FROM wikilinks").fetchall():
                if row["target_title"].lower() not in titles:
                    broken_links.append({"source": row["source_id"], "target": row["target_title"]})
            zero_queries = [
                {"query": r["query"], "kb": r["kb"], "createdAt": r["created_at"]}
                for r in conn.execute(
                    "SELECT query, kb, created_at FROM query_logs WHERE hit_count = 0 ORDER BY id DESC LIMIT 10"
                ).fetchall()
            ]
            flagged_rows = conn.execute(
                """
                SELECT f.doc_id, d.title, d.kb,
                       SUM(CASE WHEN f.outcome = 'helpful' THEN 1 ELSE 0 END) AS helpful,
                       SUM(CASE WHEN f.outcome = 'failed' THEN 1 ELSE 0 END) AS failed,
                       SUM(CASE WHEN f.outcome = 'outdated' THEN 1 ELSE 0 END) AS outdated
                FROM feedback_logs f
                JOIN documents d ON d.id = f.doc_id
                GROUP BY f.doc_id
                HAVING (failed + outdated) > 0
                ORDER BY (failed * 2 + outdated) DESC
                LIMIT 10
                """
            ).fetchall()
            needs_review = [
                {
                    "id": r["doc_id"],
                    "title": r["title"],
                    "kb": r["kb"],
                    "helpful": int(r["helpful"]),
                    "failed": int(r["failed"]),
                    "outdated": int(r["outdated"]),
                }
                for r in flagged_rows
            ]

        return {
            "healthy": len(missing_paths) == 0,
            "workspace": str(self.workspace_dir),
            "totalKnowledgeBases": len(kbs),
            "totalDocuments": total_docs,
            "draftDocuments": draft_count,
            "missingKbPaths": missing_paths,
            "brokenWikilinks": broken_links[:20],
            "recentZeroResultQueries": zero_queries,
            "needsReview": needs_review,
        }
