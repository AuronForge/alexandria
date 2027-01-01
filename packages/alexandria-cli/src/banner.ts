/**
 * ALEXANDRIA by AuronForge — Official CLI Banner & Status Helpers
 * Zero-dependency ANSI truecolor helpers aligned with alexandria-tokens.css
 * Ready to drop into packages/alexandria-cli
 */

const RESET = "\x1b[0m";
const BOLD = "\x1b[1m";
const DIM = "\x1b[2m";

const rgb = (r: number, g: number, b: number) => `\x1b[38;2;${r};${g};${b}m`;

export const ALEXANDRIA_ANSI = {
  petrol: rgb(11, 58, 80),      // #0B3A50
  cyan: rgb(0, 166, 226),       // #00A6E2
  sky: rgb(113, 209, 246),      // #71D1F6
  ice: rgb(169, 228, 255),      // #A9E4FF
  gold: rgb(255, 196, 0),       // #FFC400 (AuronForge apex & endorsement)
  paper: rgb(245, 246, 248),    // #F5F6F8
  muted: rgb(139, 152, 168),    // #8B98A8
  border: rgb(52, 65, 82),      // #344152
  canonical: rgb(16, 185, 129), // #10B981
  validated: rgb(0, 166, 226),  // #00A6E2
  draft: rgb(245, 158, 11),     // #F59E0B
  deprecated: rgb(100, 114, 134), // #647286
  blocked: rgb(239, 68, 68),    // #EF4444
} as const;

export type KnowledgeKind = "playbook" | "learning" | "app_context" | "reference" | "faq";
export type LifecycleStatus = "canonical" | "validated" | "draft" | "deprecated";

export interface AlexandriaBannerOptions {
  version?: string;
  transport?: "stdio" | "http";
  workspace?: string;
  mountedKbs?: string[];
  docsIndexed?: number;
}

export function renderAlexandriaBanner(opts: AlexandriaBannerOptions = {}): string {
  const {
    version = "1.0.0",
    transport = "stdio",
    workspace,
    mountedKbs = ["global-playbooks", "obsidian-vault", "user-faqs"],
    docsIndexed,
  } = opts;

  const { cyan, sky, gold, paper, muted, border } = ALEXANDRIA_ANSI;

  // Geometric Pharos + Library mark (Beacon rays + Tower + Open Codex base)
  const markLines = [
    ` ${gold}╲─◆─╱${RESET} `,
    `  ${cyan}╱${sky}█${cyan}╲${RESET}  `,
    `${cyan}╰─${sky}═╩═${cyan}─╯${RESET}`,
  ];

  const kbSummary = mountedKbs.map((kb) => `${sky}${kb}${RESET}`).join(` ${border}·${RESET} `);
  const metaTail = [
    workspace ? `${muted}workspace:${RESET} ${paper}${workspace}${RESET}` : "",
    typeof docsIndexed === "number" ? `${muted}docs:${RESET} ${paper}${docsIndexed}${RESET}` : "",
  ]
    .filter(Boolean)
    .join(`  ${border}│${RESET}  `);

  const textLines = [
    `${BOLD}${paper}ALEXANDRIA${RESET}  ${muted}v${version}${RESET}  ${border}│${RESET}  ${cyan}MCP:${transport}${RESET}${metaTail ? `  ${border}│${RESET}  ${metaTail}` : ""}`,
    `${muted}by AuronForge${RESET} ${gold}·${RESET} ${DIM}${paper}Conhecimento preservado. Luz para cada decisão.${RESET}`,
    `${muted}kbs:${RESET} ${kbSummary}`,
  ];

  const rows = markLines.map((mark, i) => `${mark}  ${textLines[i]}`);
  const rule = `${border}${"─".repeat(72)}${RESET}`;

  return ["", ...rows, rule, ""].join("\n");
}

export function formatLifecycleBadge(status: LifecycleStatus): string {
  const { canonical, validated, draft, deprecated } = ALEXANDRIA_ANSI;

  switch (status) {
    case "canonical":
      return `${BOLD}${canonical}◆ canonical${RESET}`;
    case "validated":
      return `${BOLD}${validated}✓ validated${RESET}`;
    case "draft":
      return `${BOLD}${draft}○ draft${RESET}`;
    case "deprecated":
      return `${DIM}${deprecated}✕ deprecated${RESET}`;
  }
}

export function formatKindBadge(kind: KnowledgeKind): string {
  const { sky, gold, ice, canonical } = ALEXANDRIA_ANSI;

  switch (kind) {
    case "playbook":
      return `${sky}[playbook]${RESET}`;
    case "learning":
      return `${gold}[learning]${RESET}`;
    case "app_context":
      return `${ice}[app_context]${RESET}`;
    case "reference":
      return `${ice}[reference]${RESET}`;
    case "faq":
      return `${canonical}[faq]${RESET}`;
  }
}

export function formatDoctorStatus(
  label: string,
  state: "ok" | "warn" | "blocked",
  detail?: string,
): string {
  const { canonical, draft, blocked, paper, muted } = ALEXANDRIA_ANSI;
  const icon =
    state === "ok"
      ? `${BOLD}${canonical}✓${RESET}`
      : state === "warn"
        ? `${BOLD}${draft}▲${RESET}`
        : `${BOLD}${blocked}✕${RESET}`;

  return `${icon} ${paper}${label}${RESET}${detail ? ` ${muted}— ${detail}${RESET}` : ""}`;
}
