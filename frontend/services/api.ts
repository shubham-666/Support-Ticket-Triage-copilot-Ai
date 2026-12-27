import type {
  AnalysisFeedItem,
  DashboardStats,
  EvaluationResult,
  GroundedSource,
  KnowledgeDoc,
  RuntimeSettings,
  TicketDetail,
  TicketSummary,
} from "@/types";

const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "") || "";

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
    cache: "no-store",
  });
  if (!res.ok) {
    const errText = await res.text();
    throw new Error(errText || `API error ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  getDashboardStats: () => apiFetch<DashboardStats>("/api/dashboard/stats"),

  listTickets: (params?: {
    status?: string;
    category?: string;
    priority?: string;
    search?: string;
  }) => {
    const qs = new URLSearchParams();
    if (params?.status) qs.set("status", params.status);
    if (params?.category) qs.set("category", params.category);
    if (params?.priority) qs.set("priority", params.priority);
    if (params?.search) qs.set("search", params.search);
    const query = qs.toString();
    return apiFetch<TicketSummary[]>(`/api/tickets${query ? `?${query}` : ""}`);
  },

  createTicket: (payload: {
    customer_name: string;
    customer_email: string;
    subject: string;
    message: string;
    auto_triage?: boolean;
  }) =>
    apiFetch<TicketDetail>("/api/tickets", {
      method: "POST",
      body: JSON.stringify({ ...payload, auto_triage: payload.auto_triage ?? true }),
    }),

  getTicket: (id: number | string) => apiFetch<TicketDetail>(`/api/tickets/${id}`),

  reTriageTicket: (id: number | string) =>
    apiFetch<TicketDetail>(`/api/tickets/${id}/triage`, { method: "POST" }),

  humanAction: (
    id: number | string,
    payload: {
      reviewer_name?: string;
      action:
        | "approve"
        | "reject"
        | "edit"
        | "escalate"
        | "override_priority"
        | "override_category"
        | "add_note";
      edited_reply?: string;
      priority?: string;
      category?: string;
      notes?: string;
    }
  ) =>
    apiFetch<TicketDetail>(`/api/tickets/${id}/action`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  listAnalysisFeed: () => apiFetch<AnalysisFeedItem[]>("/api/analysis"),

  listKnowledge: () => apiFetch<KnowledgeDoc[]>("/api/knowledge"),

  createKnowledge: (payload: {
    doc_code: string;
    title: string;
    category: string;
    content: string;
    tags: string[];
    is_policy: boolean;
    source_url?: string;
  }) =>
    apiFetch<KnowledgeDoc>("/api/knowledge", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  searchKnowledge: (query: string, category?: string, top_k = 4) =>
    apiFetch<GroundedSource[]>("/api/knowledge/search", {
      method: "POST",
      body: JSON.stringify({ query, category: category || null, top_k }),
    }),

  getLatestEvaluation: () =>
    apiFetch<EvaluationResult | null>("/api/evaluation/latest"),

  getEvaluationHistory: () =>
    apiFetch<EvaluationResult[]>("/api/evaluation/history"),

  runEvaluation: (limit = 30) =>
    apiFetch<EvaluationResult>("/api/evaluation/run", {
      method: "POST",
      body: JSON.stringify({ limit }),
    }),

  getSettings: () => apiFetch<RuntimeSettings>("/api/settings"),

  updateSettings: (payload: {
    ai_mode?: string;
    openai_model?: string;
    confidence_threshold?: number;
  }) =>
    apiFetch<RuntimeSettings>("/api/settings", {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),
};
