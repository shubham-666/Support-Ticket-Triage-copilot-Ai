import React from "react";

export function PriorityBadge({ priority }: { priority: string }) {
  const styles: Record<string, string> = {
    Critical: "bg-red-100 text-red-800 border-red-200",
    High: "bg-orange-100 text-orange-800 border-orange-200",
    Medium: "bg-amber-100 text-amber-800 border-amber-200",
    Low: "bg-slate-100 text-slate-700 border-slate-200",
  };
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${
        styles[priority] || styles.Medium
      }`}
    >
      {priority}
    </span>
  );
}

export function StatusBadge({ status }: { status: string }) {
  const styles: Record<string, string> = {
    open: "bg-blue-100 text-blue-800 border-blue-200",
    in_review: "bg-indigo-100 text-indigo-800 border-indigo-200",
    approved: "bg-emerald-100 text-emerald-800 border-emerald-200",
    resolved: "bg-emerald-100 text-emerald-800 border-emerald-200",
    escalated: "bg-rose-100 text-rose-800 border-rose-200",
    rejected: "bg-red-100 text-red-800 border-red-200",
  };
  const labels: Record<string, string> = {
    open: "Open",
    in_review: "In Review",
    approved: "Approved",
    resolved: "Resolved",
    escalated: "Escalated",
    rejected: "Rejected",
  };
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${
        styles[status] || "bg-slate-100 text-slate-700 border-slate-200"
      }`}
    >
      {labels[status] || status}
    </span>
  );
}

export function SentimentBadge({ sentiment }: { sentiment?: string | null }) {
  if (!sentiment) return <span className="text-xs text-slate-400">—</span>;
  const styles: Record<string, string> = {
    Angry: "bg-red-50 text-red-700 border-red-200",
    Urgent: "bg-orange-50 text-orange-700 border-orange-200",
    Frustrated: "bg-amber-50 text-amber-700 border-amber-200",
    Neutral: "bg-slate-50 text-slate-700 border-slate-200",
    Positive: "bg-emerald-50 text-emerald-700 border-emerald-200",
  };
  return (
    <span
      className={`inline-flex items-center px-2 py-0.5 rounded-md text-xs font-medium border ${
        styles[sentiment] || styles.Neutral
      }`}
    >
      {sentiment}
    </span>
  );
}
