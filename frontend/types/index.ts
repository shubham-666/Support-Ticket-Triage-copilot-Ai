export interface TicketSummary {
  id: number;
  ticket_code: string;
  customer_name: string;
  customer_email: string;
  subject: string;
  message: string;
  status: string;
  priority: "Low" | "Medium" | "High" | "Critical";
  category: string;
  escalated: boolean;
  internal_notes: string;
  created_at: string;
  updated_at: string;
  latest_confidence: number | null;
  latest_sentiment: string | null;
  approval_status: string | null;
}

export interface TicketAnalysis {
  id: number;
  ticket_id: number;
  actual_issue: string;
  entities: Record<string, string[]>;
  missing_info: string[];
  predicted_category: string;
  predicted_priority: string;
  sentiment: string;
  sentiment_score: number;
  confidence_score: number;
  low_confidence_flag: boolean;
  prompt_injection_detected: boolean;
  injection_details: string;
  escalation_recommended: boolean;
  escalation_reason: string;
  ai_mode: string;
  model_used: string;
  processing_time_ms: number;
  status: string;
  created_at: string;
}

export interface GroundedSource {
  doc_code: string;
  title: string;
  category: string;
  is_policy: boolean;
  relevance_score: number;
  snippet: string;
  source_url: string;
}

export interface GeneratedResponse {
  id: number;
  ticket_id: number;
  draft_reply: string;
  edited_reply: string | null;
  final_reply: string | null;
  grounding_score: number;
  grounded_sources: GroundedSource[];
  unsupported_claims: string[];
  validation_passed: boolean;
  validation_notes: string;
  approval_status: string;
  created_at: string;
  updated_at: string;
}

export interface ApprovalHistoryItem {
  id: number;
  ticket_id: number;
  reviewer_name: string;
  action: string;
  previous_value: string;
  new_value: string;
  notes: string;
  created_at: string;
}

export interface ToolCallLog {
  tool_name: string;
  arguments: Record<string, unknown>;
  result_summary: Record<string, unknown>;
  success: boolean;
  error?: string | null;
  duration_ms: number;
}

export interface AgentExecutionLog {
  id: number;
  ticket_id: number;
  agent_name: string;
  step_order: number;
  status: string;
  input_summary: Record<string, unknown>;
  output_summary: Record<string, unknown>;
  tool_calls: ToolCallLog[];
  duration_ms: number;
  error_message: string;
  created_at: string;
}

export interface TicketDetail extends TicketSummary {
  analysis: TicketAnalysis | null;
  response: GeneratedResponse | null;
  approvals: ApprovalHistoryItem[];
  execution_logs: AgentExecutionLog[];
}

export interface DashboardStats {
  total_tickets: number;
  open_tickets: number;
  high_priority_tickets: number;
  resolved_tickets: number;
  escalated_tickets: number;
  pending_approval_tickets: number;
  category_distribution: Record<string, number>;
  priority_distribution: Record<string, number>;
  sentiment_distribution: Record<string, number>;
  avg_confidence: number;
  avg_grounding_score: number;
  avg_processing_time_ms: number;
  ai_mode: string;
  model_used: string;
  recent_tickets: TicketSummary[];
}

export interface KnowledgeDoc {
  id: number;
  doc_code: string;
  title: string;
  category: string;
  content: string;
  tags: string[];
  is_policy: boolean;
  source_url: string;
  created_at: string;
  updated_at: string;
}

export interface EvaluationCaseResult {
  case_id: string;
  subject: string;
  expected_category: string;
  predicted_category: string;
  category_match: boolean;
  expected_priority: string;
  predicted_priority: string;
  priority_match: boolean;
  expected_sentiment: string;
  predicted_sentiment: string;
  sentiment_match: boolean;
  expected_escalation: boolean;
  predicted_escalation: boolean;
  grounding_score: number;
  confidence_score: number;
  validation_passed: boolean;
  processing_time_ms: number;
}

export interface EvaluationResult {
  id: number;
  run_id: string;
  total_cases: number;
  ticket_classification_accuracy: number;
  priority_classification_accuracy: number;
  sentiment_detection_accuracy: number;
  response_quality_score: number;
  knowledge_grounding_rate: number;
  escalation_precision: number;
  escalation_recall: number;
  escalation_f1: number;
  avg_processing_time_ms: number;
  ai_mode: string;
  model_used: string;
  per_case_results: EvaluationCaseResult[];
  created_at: string;
}

export interface RuntimeSettings {
  ai_mode: string;
  effective_ai_mode: string;
  openai_model: string;
  openai_key_configured: boolean;
  confidence_threshold: number;
  ai_timeout_seconds: number;
  ai_max_retries: number;
}

export interface AnalysisFeedItem {
  analysis_id: number;
  ticket_id: number;
  ticket_code: string;
  subject: string;
  actual_issue: string;
  predicted_category: string;
  predicted_priority: string;
  sentiment: string;
  confidence_score: number;
  low_confidence_flag: boolean;
  prompt_injection_detected: boolean;
  escalation_recommended: boolean;
  escalation_reason: string;
  ai_mode: string;
  model_used: string;
  processing_time_ms: number;
  created_at: string;
  steps: {
    agent_name: string;
    step_order: number;
    status: string;
    duration_ms: number;
    tool_calls: ToolCallLog[];
  }[];
}
