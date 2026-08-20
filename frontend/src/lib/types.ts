export type Locale = "en" | "ar";

export interface DimensionMeta {
  id: string;
  name: string;
  name_ar: string;
  factors: string;
}

export interface NodeMeta {
  id: string;
  name: string;
  name_ar: string;
  desc?: string;
  desc_ar?: string;
  description?: string;
  description_ar?: string;
}

export interface Citation {
  chunk_id: string;
  document_id: string;
  document_title: string;
  authority: string;
  section: string;
  page: number;
  bbox: [number, number, number, number];
  quoted_text: string;
  language: string;
  score?: number;
}

export interface Rationale {
  document_id: string;
  document_title: string;
  section: string;
  status: string;
  rationale: string;
}

export type CellStatus = "met" | "partial" | "unmet" | "unknown" | "na";

export interface MatrixCell {
  dimension: string;
  node: string;
  status: CellStatus;
  citations: Citation[];
  rationales: Rationale[];
  confidence: number;
}

export interface MatrixRow {
  dimension: DimensionMeta;
  cells: Record<string, MatrixCell>;
  coverage_pct: number;
  weight: number;
  row_score: number;
  weighted_score: number;
}

export interface Assessment {
  assessment_id: string;
  system_id: string;
  workspace_id: string;
  mode: string;
  rows: MatrixRow[];
  nodes: NodeMeta[];
  overall_score: number;
  band: string;
  formula: string;
  status_distribution: Record<string, number>;
  blocking_gap_count: number;
  band_override_reason?: string | null;
  band_before_override?: string | null;
}

export interface EvaluateResult {
  status: string; // "ok" | "no_evidence"
  reason?: string;
  nearest_evidence?: Citation[];
  dimension?: DimensionMeta;
  node?: NodeMeta;
  cell?: MatrixCell;
  [key: string]: unknown;
}

export interface GapFinding {
  id: string;
  gap_type: "standards" | "policy" | "implementation" | string;
  severity: "blocking" | "high" | "medium" | "low" | string;
  severity_explanation: string;
  dimension: DimensionMeta;
  node: NodeMeta;
  status: string;
  confidence: number;
  citations: Citation[];
  rationales: Rationale[];
  remediation: string;
  weight: number;
}

export interface GapsResponse {
  assessment_id: string;
  total: number;
  by_type_counts: Record<string, number>;
  by_severity_counts: Record<string, number>;
  grouped: {
    standards: GapFinding[];
    policy: GapFinding[];
    implementation: GapFinding[];
  };
  findings: GapFinding[];
}

export interface DocumentSummary {
  id: string;
  authority: string;
  title: string;
  title_ar: string;
  publisher: string;
  year: number;
  language: string;
  doc_type: string;
  provision_count: number;
  dimension_pips: string[];
}

export interface Provision {
  section: string;
  text: string;
  text_ar?: string;
  dimensions: string[];
}

export interface DocumentDetail extends DocumentSummary {
  url?: string;
  provisions: Provision[];
}

export interface CoverageRow {
  dimension: string;
  name: string;
  name_ar: string;
  provision_count: number;
  status: string;
}

export interface CoverageResponse {
  workspace_id: string;
  rows: CoverageRow[];
  summary: Record<string, unknown>;
}

export interface PipelineNode {
  id: string;
  name: string;
  name_ar: string;
  desc: string;
  desc_ar: string;
  mapped_documents: string[];
  node_score: number;
  status_counts: Record<string, number>;
}

export interface PipelineResponse {
  workspace_id: string;
  system_id: string;
  nodes: PipelineNode[];
}

export interface ScenarioStep {
  what_happened: string;
  what_happened_ar?: string;
  triggering_policies: Citation[];
  recommended_actions?: string[] | { text: string; text_ar?: string }[];
  [key: string]: unknown;
}

export interface Scenario {
  id: string;
  title: string;
  title_ar: string;
  summary: string;
  summary_ar?: string;
  steps: ScenarioStep[];
}

export interface ScenariosResponse {
  assessment_id: string;
  scenarios: Scenario[];
}

export interface WeightsResponse {
  assessment_id: string;
  mode: string;
  weights: {
    dimension: string;
    name: string;
    name_ar: string;
    weight: number;
    rationale: string | null;
  }[];
}

export const NODE_ORDER = ["SRC", "C", "PP", "M", "P", "D", "SINK"];
