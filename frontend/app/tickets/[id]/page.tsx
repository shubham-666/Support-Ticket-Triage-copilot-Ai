"use client";

import React, { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import {
  ArrowLeft,
  AlertTriangle,
  CheckCircle2,
  XCircle,
  BookOpen,
  ShieldAlert,
  Cpu,
  Save,
  RefreshCw,
  FileText,
} from "lucide-react";
import { api } from "@/services/api";
import type { TicketDetail } from "@/types";
import { PriorityBadge, SentimentBadge, StatusBadge } from "@/components/Badges";

export default function TicketDetailPage() {
  const params = useParams();
  const ticketId = String(params.id);

  const [ticket, setTicket] = useState<TicketDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [replyText, setReplyText] = useState("");
  const [reviewerName, setReviewerName] = useState("Senior Support Agent");
  const [noteText, setNoteText] = useState("");
  const [busy, setBusy] = useState(false);
  const [banner, setBanner] = useState("");

  const load = async () => {
    setLoading(true);
    try {
      const data = await api.getTicket(ticketId);
      setTicket(data);
      setReplyText(
        data.response?.final_reply ||
          data.response?.edited_reply ||
          data.response?.draft_reply ||
          ""
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ticketId]);

  const handleAction = async (
    action:
      | "approve"
      | "reject"
      | "edit"
      | "escalate"
      | "override_priority"
      | "override_category"
      | "add_note",
    extra?: { priority?: string; category?: string }
  ) => {
    setBusy(true);
    setBanner("");
    try {
      const updated = await api.humanAction(ticketId, {
        reviewer_name: reviewerName,
        action,
        edited_reply: replyText,
        priority: extra?.priority,
        category: extra?.category,
        notes: noteText,
      });
      setTicket(updated);
      setNoteText("");
      setBanner(`Action '${action}' saved to audit log.`);
    } finally {
      setBusy(false);
    }
  };

  const handleReTriage = async () => {
    setBusy(true);
    setBanner("");
    try {
      const updated = await api.reTriageTicket(ticketId);
      setTicket(updated);
      setReplyText(updated.response?.draft_reply || "");
      setBanner("Re-ran 5-agent triage workflow.");
    } finally {
      setBusy(false);
    }
  };

  if (loading || !ticket) {
    return <div className="py-12 text-center text-slate-500">Loading ticket details...</div>;
  }

  const analysis = ticket.analysis;
  const response = ticket.response;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <Link
            href="/tickets"
            className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-500 hover:text-slate-800 mb-2"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            Back to All Tickets
          </Link>
          <div className="flex flex-wrap items-center gap-2.5">
            <h1 className="text-xl sm:text-2xl font-bold text-slate-900">{ticket.subject}</h1>
            <StatusBadge status={ticket.status} />
            <PriorityBadge priority={ticket.priority} />
          </div>
          <p className="text-xs text-slate-500 mt-1 font-mono">
            {ticket.ticket_code} • {ticket.customer_name} ({ticket.customer_email})
          </p>
        </div>

        <button
          type="button"
          disabled={busy}
          onClick={handleReTriage}
          className="inline-flex items-center gap-2 px-3.5 py-2 rounded-xl border border-slate-300 bg-white text-xs font-medium text-slate-700 hover:bg-slate-50 self-start"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${busy ? "animate-spin" : ""}`} />
          Re-run AI Triage
        </button>
      </div>

      {banner && (
        <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-sm text-emerald-800">
          {banner}
        </div>
      )}

      {/* Safety / Escalation Alerts */}
      {analysis?.prompt_injection_detected && (
        <div className="p-4 rounded-2xl bg-red-50 border border-red-200 flex items-start gap-3">
          <ShieldAlert className="w-5 h-5 text-red-600 shrink-0 mt-0.5" />
          <div>
            <div className="text-sm font-semibold text-red-900">
              Prompt Injection / Policy Bypass Attempt Detected
            </div>
            <p className="text-xs text-red-700 mt-0.5">{analysis.injection_details}</p>
          </div>
        </div>
      )}

      {analysis?.escalation_recommended && (
        <div className="p-4 rounded-2xl bg-amber-50 border border-amber-200 flex items-start gap-3">
          <AlertTriangle className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
          <div>
            <div className="text-sm font-semibold text-amber-900">
              Escalation Recommended by Quality Agent
            </div>
            <p className="text-xs text-amber-800 mt-0.5">{analysis.escalation_reason}</p>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left 2 columns: Original message, Generated Reply + Human Approval, Logs */}
        <div className="lg:col-span-2 space-y-6">
          {/* Original Customer Message */}
          <section className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
            <h2 className="text-sm font-semibold text-slate-900 mb-2">Original Customer Message</h2>
            <p className="text-sm text-slate-700 whitespace-pre-wrap leading-relaxed bg-slate-50 p-4 rounded-xl border border-slate-100">
              {ticket.message}
            </p>
          </section>

          {/* Draft Response & Human-in-the-Loop Controls */}
          <section className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="text-sm font-semibold text-slate-900">
                  AI-Generated Customer Reply (Human Review Required)
                </h2>
                <p className="text-xs text-slate-500">
                  Replies are never sent automatically. Edit, approve, or escalate below.
                </p>
              </div>
              {response && (
                <span className="text-xs font-medium px-2.5 py-1 rounded-full bg-slate-100 text-slate-700">
                  Approval: <strong className="uppercase">{response.approval_status}</strong> • Grounding:{" "}
                  <strong>{Math.round(response.grounding_score * 100)}%</strong>
                </span>
              )}
            </div>

            <textarea
              rows={8}
              value={replyText}
              onChange={(e) => setReplyText(e.target.value)}
              className="w-full p-3.5 rounded-xl border border-slate-300 text-sm text-slate-800 leading-relaxed focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />

            {response && response.unsupported_claims.length > 0 && (
              <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-xs text-red-700">
                <strong>Unsupported Claims Flagged:</strong> {response.unsupported_claims.join("; ")}
              </div>
            )}

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-1">
              <div>
                <label className="block text-xs font-medium text-slate-600 mb-1">
                  Reviewer Name
                </label>
                <input
                  type="text"
                  value={reviewerName}
                  onChange={(e) => setReviewerName(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-600 mb-1">
                  Internal Note (Optional)
                </label>
                <input
                  type="text"
                  value={noteText}
                  onChange={(e) => setNoteText(e.target.value)}
                  placeholder="Reason for approval, edit, or escalation..."
                  className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
                />
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-2.5 pt-2">
              <button
                type="button"
                disabled={busy}
                onClick={() => handleAction("approve")}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-emerald-600 text-white text-xs font-semibold hover:bg-emerald-700 disabled:opacity-50"
              >
                <CheckCircle2 className="w-4 h-4" />
                Approve Reply
              </button>
              <button
                type="button"
                disabled={busy}
                onClick={() => handleAction("edit")}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-indigo-600 text-white text-xs font-semibold hover:bg-indigo-700 disabled:opacity-50"
              >
                <Save className="w-4 h-4" />
                Save Draft Edit
              </button>
              <button
                type="button"
                disabled={busy}
                onClick={() => handleAction("escalate")}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-amber-600 text-white text-xs font-semibold hover:bg-amber-700 disabled:opacity-50"
              >
                <AlertTriangle className="w-4 h-4" />
                Escalate Ticket
              </button>
              <button
                type="button"
                disabled={busy}
                onClick={() => handleAction("reject")}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl border border-red-300 text-red-700 text-xs font-semibold hover:bg-red-50 disabled:opacity-50"
              >
                <XCircle className="w-4 h-4" />
                Reject
              </button>
              <button
                type="button"
                disabled={busy || !noteText.trim()}
                onClick={() => handleAction("add_note")}
                className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-slate-300 text-slate-700 text-xs font-medium hover:bg-slate-50 disabled:opacity-50"
              >
                <FileText className="w-4 h-4" />
                Add Note Only
              </button>
            </div>
          </section>

          {/* 5-Agent Execution Trace */}
          <section className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
            <div className="flex items-center gap-2 mb-4">
              <Cpu className="w-4 h-4 text-indigo-600" />
              <h2 className="text-sm font-semibold text-slate-900">
                Multi-Agent Execution Trace ({ticket.execution_logs.length} steps)
              </h2>
            </div>
            <div className="space-y-3">
              {ticket.execution_logs.map((log) => (
                <div
                  key={log.id}
                  className="p-3.5 rounded-xl border border-slate-200 bg-slate-50/60 text-xs space-y-1.5"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-slate-900">{log.agent_name}</span>
                    <span className="text-slate-500 font-mono">
                      {log.status} • {log.duration_ms} ms
                    </span>
                  </div>
                  {log.tool_calls.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {log.tool_calls.map((tc, i) => (
                        <span
                          key={i}
                          className="px-2 py-0.5 rounded bg-indigo-50 text-indigo-700 border border-indigo-200 font-mono"
                        >
                          {tc.tool_name}() • {tc.duration_ms}ms
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </section>
        </div>

        {/* Right column: Structured AI Analysis, KB Sources, Overrides, Audit */}
        <div className="space-y-6">
          {/* Structured AI Analysis */}
          {analysis && (
            <section className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs space-y-4">
              <h2 className="text-sm font-semibold text-slate-900">AI Triage Summary</h2>
              <dl className="space-y-2.5 text-xs">
                <div className="flex justify-between items-center">
                  <dt className="text-slate-500">Predicted Category</dt>
                  <dd className="font-semibold text-slate-900">{analysis.predicted_category}</dd>
                </div>
                <div className="flex justify-between items-center">
                  <dt className="text-slate-500">Predicted Priority</dt>
                  <dd>
                    <PriorityBadge priority={analysis.predicted_priority} />
                  </dd>
                </div>
                <div className="flex justify-between items-center">
                  <dt className="text-slate-500">Sentiment</dt>
                  <dd>
                    <SentimentBadge sentiment={analysis.sentiment} />
                  </dd>
                </div>
                <div className="flex justify-between items-center">
                  <dt className="text-slate-500">Confidence Score</dt>
                  <dd className="font-mono font-semibold text-indigo-600">
                    {Math.round(analysis.confidence_score * 100)}%
                    {analysis.low_confidence_flag && " (LOW)"}
                  </dd>
                </div>
                <div className="flex justify-between items-center">
                  <dt className="text-slate-500">Engine / Model</dt>
                  <dd className="font-mono text-slate-700">
                    {analysis.ai_mode} ({analysis.model_used})
                  </dd>
                </div>
              </dl>

              <div>
                <div className="text-xs font-medium text-slate-500 mb-1">Extracted Issue</div>
                <p className="text-xs text-slate-800 bg-slate-50 p-2.5 rounded-lg border border-slate-100">
                  {analysis.actual_issue}
                </p>
              </div>

              <div>
                <div className="text-xs font-medium text-slate-500 mb-1">Missing Information</div>
                {analysis.missing_info.length === 0 ? (
                  <p className="text-xs text-emerald-700">No critical information missing.</p>
                ) : (
                  <ul className="list-disc list-inside text-xs text-amber-800 space-y-1">
                    {analysis.missing_info.map((m, idx) => (
                      <li key={idx}>{m}</li>
                    ))}
                  </ul>
                )}
              </div>

              {/* Human Priority/Category Override */}
              <div className="pt-2 border-t border-slate-100 space-y-2">
                <div className="text-xs font-semibold text-slate-700">Human Override</div>
                <div className="grid grid-cols-2 gap-2">
                  <select
                    aria-label="Override priority"
                    value={ticket.priority}
                    onChange={(e) =>
                      handleAction("override_priority", { priority: e.target.value })
                    }
                    className="px-2 py-1.5 rounded-lg border border-slate-300 text-xs bg-white"
                  >
                    <option value="Low">Low</option>
                    <option value="Medium">Medium</option>
                    <option value="High">High</option>
                    <option value="Critical">Critical</option>
                  </select>
                  <select
                    aria-label="Override category"
                    value={ticket.category}
                    onChange={(e) =>
                      handleAction("override_category", { category: e.target.value })
                    }
                    className="px-2 py-1.5 rounded-lg border border-slate-300 text-xs bg-white"
                  >
                    <option value="Technical Issue">Technical Issue</option>
                    <option value="Billing">Billing</option>
                    <option value="Account Access">Account Access</option>
                    <option value="Refund">Refund</option>
                    <option value="General Inquiry">General Inquiry</option>
                    <option value="Other">Other</option>
                  </select>
                </div>
              </div>
            </section>
          )}

          {/* Retrieved Knowledge Sources */}
          <section className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs space-y-3">
            <div className="flex items-center gap-2">
              <BookOpen className="w-4 h-4 text-indigo-600" />
              <h2 className="text-sm font-semibold text-slate-900">Retrieved Knowledge Sources</h2>
            </div>
            {response && response.grounded_sources.length > 0 ? (
              <div className="space-y-2.5">
                {response.grounded_sources.map((src) => (
                  <div
                    key={src.doc_code}
                    className="p-3 rounded-xl border border-slate-200 bg-slate-50 text-xs space-y-1"
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-mono font-semibold text-indigo-700">
                        {src.doc_code}
                      </span>
                      <span className="text-slate-500">
                        Score: {Math.round(src.relevance_score * 100)}%
                      </span>
                    </div>
                    <div className="font-medium text-slate-900">{src.title}</div>
                    <p className="text-slate-600 line-clamp-3">{src.snippet}</p>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-xs text-slate-500">No knowledge sources retrieved.</p>
            )}
          </section>

          {/* Internal Notes & Approval History */}
          <section className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs space-y-3">
            <h2 className="text-sm font-semibold text-slate-900">Approval &amp; Audit History</h2>
            {ticket.internal_notes && (
              <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-200 text-xs text-slate-700 whitespace-pre-wrap">
                {ticket.internal_notes}
              </div>
            )}
            {ticket.approvals.length === 0 ? (
              <p className="text-xs text-slate-400">No human review actions recorded yet.</p>
            ) : (
              <div className="space-y-2">
                {ticket.approvals.map((a) => (
                  <div key={a.id} className="text-xs border-l-2 border-indigo-400 pl-2.5 py-0.5">
                    <div className="font-medium text-slate-800">
                      {a.reviewer_name} • <span className="uppercase">{a.action}</span>
                    </div>
                    {a.new_value && (
                      <div className="text-slate-500">
                        {a.previous_value ? `${a.previous_value} → ` : ""}
                        {a.new_value}
                      </div>
                    )}
                    {a.notes && <div className="text-slate-600 italic">{a.notes}</div>}
                  </div>
                ))}
              </div>
            )}
          </section>
        </div>
      </div>
    </div>
  );
}
