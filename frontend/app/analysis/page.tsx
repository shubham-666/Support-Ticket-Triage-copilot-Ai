"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Cpu, ShieldAlert, AlertTriangle, ArrowRight } from "lucide-react";
import { api } from "@/services/api";
import type { AnalysisFeedItem } from "@/types";
import { PriorityBadge, SentimentBadge } from "@/components/Badges";

export default function AIAnalysisPage() {
  const [items, setItems] = useState<AnalysisFeedItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .listAnalysisFeed()
      .then(setItems)
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">AI Analysis &amp; Agent Telemetry</h1>
        <p className="text-sm text-slate-500 mt-0.5">
          Inspect structured outputs, tool invocations, confidence scores, and safety flags across the 5-agent pipeline.
        </p>
      </div>

      {loading ? (
        <div className="py-12 text-center text-slate-400">Loading AI analysis logs...</div>
      ) : items.length === 0 ? (
        <div className="bg-white rounded-2xl border border-slate-200 p-8 text-center text-slate-500">
          No AI analyses recorded yet. Create a ticket to trigger the 5-agent workflow.
        </div>
      ) : (
        <div className="space-y-4">
          {items.map((item) => (
            <div
              key={item.analysis_id}
              className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs space-y-3"
            >
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-xs font-semibold text-indigo-600">
                      {item.ticket_code}
                    </span>
                    <h2 className="text-sm font-semibold text-slate-900">{item.subject}</h2>
                  </div>
                  <p className="text-xs text-slate-600 mt-1">{item.actual_issue}</p>
                </div>
                <Link
                  href={`/tickets/${item.ticket_id}`}
                  className="inline-flex items-center gap-1 text-xs font-medium text-indigo-600 hover:text-indigo-800 shrink-0"
                >
                  Inspect Ticket <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>

              <div className="flex flex-wrap items-center gap-2 text-xs">
                <span className="px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-700 font-medium">
                  {item.predicted_category}
                </span>
                <PriorityBadge priority={item.predicted_priority} />
                <SentimentBadge sentiment={item.sentiment} />
                <span className="font-mono text-slate-600">
                  Confidence: <strong>{Math.round(item.confidence_score * 100)}%</strong>
                </span>
                <span className="font-mono text-slate-500">
                  {item.processing_time_ms} ms • {item.ai_mode}
                </span>
                {item.escalation_recommended && (
                  <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-amber-100 text-amber-800 font-medium">
                    <AlertTriangle className="w-3 h-3" /> Escalation Flagged
                  </span>
                )}
                {item.prompt_injection_detected && (
                  <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-red-100 text-red-800 font-medium">
                    <ShieldAlert className="w-3 h-3" /> Prompt Injection Blocked
                  </span>
                )}
              </div>

              {item.steps.length > 0 && (
                <div className="grid grid-cols-1 sm:grid-cols-5 gap-2 pt-2 border-t border-slate-100">
                  {item.steps.map((s) => (
                    <div
                      key={s.step_order}
                      className="p-2.5 rounded-xl bg-slate-50 border border-slate-200 text-[11px]"
                    >
                      <div className="flex items-center gap-1 font-semibold text-slate-800">
                        <Cpu className="w-3 h-3 text-indigo-600 shrink-0" />
                        <span className="truncate">Step {s.step_order}</span>
                      </div>
                      <div className="text-slate-600 truncate mt-0.5">
                        {s.agent_name.replace(/^Agent \d+:\s*/, "")}
                      </div>
                      <div className="text-slate-400 font-mono mt-1">
                        {s.duration_ms}ms • {s.tool_calls.length} tools
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
