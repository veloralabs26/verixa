import type {
  Assessment,
  CoverageResponse,
  DimensionMeta,
  DocumentDetail,
  DocumentSummary,
  EvaluateResult,
  GapsResponse,
  NodeMeta,
  PipelineResponse,
  ScenariosResponse,
  WeightsResponse,
} from "./types";

const BACKEND_URL = process.env.BACKEND_URL ?? "http://localhost:8000";

const WORKSPACE = "ksa-health";
const SYSTEM = "wearable-seizure-forecast";
const ASSESSMENT = "main";

function base(): string {
  if (typeof window === "undefined") {
    // Server-side: call backend directly to avoid an extra hop.
    return `${BACKEND_URL}/api`;
  }
  return "/api/proxy";
}

async function getJSON<T>(path: string, opts?: RequestInit): Promise<T> {
  const url = `${base()}${path}`;
  const res = await fetch(url, { cache: "no-store", ...opts });
  if (!res.ok) {
    throw new Error(`Request failed: ${url} (${res.status})`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  dimensions: () => getJSON<{ factors: string[]; dimensions: DimensionMeta[] }>("/meta/dimensions"),
  nodes: () => getJSON<{ nodes: NodeMeta[] }>("/meta/nodes"),
  documents: () =>
    getJSON<{ workspace_id: string; documents: DocumentSummary[] }>(
      `/workspaces/${WORKSPACE}/corpus/documents`
    ),
  document: (id: string) =>
    getJSON<DocumentDetail>(`/workspaces/${WORKSPACE}/corpus/documents/${id}`),
  documentFileUrl: (id: string) =>
    `/api/proxy/workspaces/${WORKSPACE}/corpus/documents/${id}/file`,
  coverage: () =>
    getJSON<CoverageResponse>(`/workspaces/${WORKSPACE}/corpus/coverage`),
  system: () => getJSON(`/workspaces/${WORKSPACE}/systems/${SYSTEM}`),
  pipeline: () =>
    getJSON<PipelineResponse>(`/workspaces/${WORKSPACE}/systems/${SYSTEM}/pipeline`),
  assessment: (mode: "finetuned" | "foundation" = "finetuned") =>
    getJSON<Assessment>(
      `/workspaces/${WORKSPACE}/assessments/${ASSESSMENT}?mode=${mode}`
    ),
  evaluate: (dimension: string, node: string) =>
    getJSON<EvaluateResult>(
      `/workspaces/${WORKSPACE}/assessments/${ASSESSMENT}/dimensions/${dimension}/nodes/${node}/evaluate`,
      { method: "POST" }
    ),
  gaps: () =>
    getJSON<GapsResponse>(`/workspaces/${WORKSPACE}/assessments/${ASSESSMENT}/gaps`),
  scenarios: () =>
    getJSON<ScenariosResponse>(
      `/workspaces/${WORKSPACE}/assessments/${ASSESSMENT}/scenarios`
    ),
  weights: (mode: "finetuned" | "foundation" = "finetuned") =>
    getJSON<WeightsResponse>(
      `/workspaces/${WORKSPACE}/assessments/${ASSESSMENT}/weights?mode=${mode}`
    ),
  audit: () => getJSON(`/workspaces/${WORKSPACE}/audit`),
};

export const IDS = { WORKSPACE, SYSTEM, ASSESSMENT };
