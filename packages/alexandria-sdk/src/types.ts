export type DocumentType = "playbook" | "learning" | "app_context" | "reference" | "faq";
export type DocumentStatus = "draft" | "validated" | "canonical" | "deprecated";
export type KnowledgeBaseKind = "playbooks" | "learnings" | "context" | "obsidian" | "faq" | "mixed";

export interface KnowledgeBase {
  slug: string;
  name: string;
  path: string;
  kind: KnowledgeBaseKind;
  description?: string;
  scope?: "global" | "project" | "personal";
  readOnly?: boolean;
  tags?: string[];
}

export interface SearchHit {
  id: string;
  kb: string;
  type: DocumentType;
  title: string;
  status: DocumentStatus;
  score: number;
  summary?: string;
  body?: string;
  tags: string[];
  wikilinks: string[];
}

export interface AlexandriaClientOptions {
  workspaceDir: string;
  pythonBin?: string;
  coreSrcDir?: string;
}
