from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from alexandria_core.domain.models import KnowledgeBase, KnowledgeDocument, ProjectConfig, SearchHit


class EmbeddingProvider(ABC):
    """Future extension point (Wave 2+) for local or API-based vector embeddings."""

    @abstractmethod
    def embed(self, texts: list[str]) -> list[list[float]]:
        """Generate dense embedding vectors for a batch of text chunks."""


class KnowledgeStore(ABC):
    """Storage abstraction enabling Local-First (Markdown + SQLite) today
    and Centralized Server (PostgreSQL + pgvector) in Wave 4.
    """

    @abstractmethod
    def init_workspace(self) -> dict[str, Any]:
        """Initialize workspace directories, default KBs, and index."""

    @abstractmethod
    def list_kbs(self) -> list[KnowledgeBase]:
        """Return all registered Knowledge Bases."""

    @abstractmethod
    def register_kb(self, kb: KnowledgeBase) -> KnowledgeBase:
        """Create or register a Knowledge Base (internal or external Obsidian vault)."""

    @abstractmethod
    def mount_project(self, project: ProjectConfig) -> ProjectConfig:
        """Register or update a project and its mounted Knowledge Bases."""

    @abstractmethod
    def sync_all(self, kb_slug: str | None = None) -> dict[str, Any]:
        """Re-index Markdown files into the search index."""

    @abstractmethod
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
        """Search documents with contextual ranking."""

    @abstractmethod
    def get_document(self, doc_id: str) -> KnowledgeDocument | None:
        """Fetch a single document by ID."""

    @abstractmethod
    def save_document(self, doc: KnowledgeDocument) -> KnowledgeDocument:
        """Validate, scan for secrets, persist as Markdown, and index."""

    @abstractmethod
    def update_status(self, doc_id: str, new_status: str) -> KnowledgeDocument:
        """Transition document maturity status."""

    @abstractmethod
    def get_project_briefing(self, project_id: str, limit: int = 10) -> dict[str, Any]:
        """Assemble a compact contextual briefing for a project."""

    @abstractmethod
    def doctor(self) -> dict[str, Any]:
        """Inspect workspace integrity, broken wikilinks, drafts, and zero-result queries."""
