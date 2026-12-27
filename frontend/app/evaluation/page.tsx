"use client";

import React, { useEffect, useState } from "react";
import { Play, BarChart3, CheckCircle2, XCircle, Loader2 } from "lucide-react";
import { api } from "@/services/api";
import type { EvaluationResult } from "@/types";

export default function EvaluationPage() {
  const [latest, setLatest] = useState<EvaluationResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);

  const loadLatest = async () => {
    setLoading(true);
    try {
      const data = await api.getLatestEvaluation();
      setLatest(data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadLatest();
  }, []);

  const handleRun = async () => {
    setRunning(true);
    try {
      const result = await api.runEvaluation(30);
      setLatest(result);
    } finally {
      setRunning(false);
    }
  };

  const pct = (v: number) => `${(v * 100).toFixed(1)}%`;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">AI Evaluation &amp; Benchmarks</h1>
          <p className="text-sm text-slate-500 mt-0.5">
            Measure real classification, priority, sentiment, grounding, and escalation F1 across 30 labeled synthetic tickets.
          </p>
        </div>
        <button
          type="button"
          disabled={running}
          onClick={handleRun}
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 disabled:opacity-60 self-start"
        >
          {running ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              Running 30-Case Evaluation...
            </>
          ) : (
            <>
              <Play className="w-4 h-4" />
              Run Evaluation Suite (30 Cases)
            </>
          )}
        </button>
      </div>

      {loading ? (
        <div className="py-12 text-center text-slate-400">Loading evaluation results...</div>
      ) : !latest ? (
        <div className="bg-white rounded-2xl border border-slate-200 p-8 text-center space-y-3">
          <BarChart3 className="w-8 h-8 text-indigo-500 mx-auto" />
          <div className="text-sm font-medium text-slate-800">No evaluation runs recorded yet</div>
          <p className="text-xs text-slate-500">
            Click &ldquo;Run Evaluation Suite (30 Cases)&rdquo; above to execute the live multi-agent benchmark.
          </p>
        </div>
      ) : (
        <>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            <div className="bg-white rounded-2xl border border-slate-200 p-4">
              <div className="text-xs text-slate-500">Category Accuracy</div>
              <div className="text-2xl font-bold text-indigo-600 mt-1">
                {pct(latest.ticket_classification_accuracy)}
              </div>
            </div>
            <div className="bg-white rounded-2xl border border-slate-200 p-4">
              <div className="text-xs text-slate-500">Priority Accuracy</div>
              <div className="text-2xl font-bold text-slate-900 mt-1">
                {pct(latest.priority_classification_accuracy)}
              </div>
            </div>
            <div className="bg-white rounded-2xl border border-slate-200 p-4">
              <div className="text-xs text-slate-500">Sentiment Accuracy</div>
              <div className="text-2xl font-bold text-slate-900 mt-1">
                {pct(latest.sentiment_detection_accuracy)}
              </div>
            </div>
            <div className="bg-white rounded-2xl border border-slate-200 p-4">
              <div className="text-xs text-slate-500">Knowledge Grounding</div>
              <div className="text-2xl font-bold text-emerald-600 mt-1">
                {pct(latest.knowledge_grounding_rate)}
              </div>
            </div>
            <div className="bg-white rounded-2xl border border-slate-200 p-4">
              <div className="text-xs text-slate-500">Response Quality</div>
              <div className="text-2xl font-bold text-slate-900 mt-1">
                {pct(latest.response_quality_score)}
              </div>
            </div>
            <div className="bg-white rounded-2xl border border-slate-200 p-4">
              <div className="text-xs text-slate-500">Escalation Precision</div>
              <div className="text-2xl font-bold text-slate-900 mt-1">
                {pct(latest.escalation_precision)}
              </div>
            </div>
            <div className="bg-white rounded-2xl border border-slate-200 p-4">
              <div className="text-xs text-slate-500">Escalation Recall / F1</div>
              <div className="text-2xl font-bold text-slate-900 mt-1">
                {pct(latest.escalation_recall)} / {pct(latest.escalation_f1)}
              </div>
            </div>
            <div className="bg-white rounded-2xl border border-slate-200 p-4">
              <div className="text-xs text-slate-500">Avg Latency</div>
              <div className="text-2xl font-bold text-slate-900 mt-1">
                {latest.avg_processing_time_ms} ms
              </div>
            </div>
          </div>

          <div className="bg-white rounded-2xl border border-slate-200 shadow-xs overflow-hidden">
            <div className="px-5 py-3.5 border-b border-slate-100 flex flex-wrap justify-between items-center text-xs text-slate-500">
              <span>
                Run ID: <strong className="font-mono text-slate-800">{latest.run_id}</strong> •{" "}
                {latest.total_cases} Cases
              </span>
              <span>
                Engine: <strong className="uppercase">{latest.ai_mode}</strong> ({latest.model_used})
              </span>
            </div>
            <div
              tabIndex={0}
              role="region"
              aria-label="Per-case evaluation results"
              className="overflow-x-auto"
            >
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="bg-slate-50 border-b border-slate-200 font-semibold text-slate-600">
                    <th className="py-2.5 px-3">Case</th>
                    <th className="py-2.5 px-3">Subject</th>
                    <th className="py-2.5 px-3">Category (Exp / Pred)</th>
                    <th className="py-2.5 px-3">Priority (Exp / Pred)</th>
                    <th className="py-2.5 px-3">Sentiment (Exp / Pred)</th>
                    <th className="py-2.5 px-3">Grounding</th>
                    <th className="py-2.5 px-3">Time</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {latest.per_case_results.map((c) => (
                    <tr key={c.case_id} className="hover:bg-slate-50">
                      <td className="py-2.5 px-3 font-mono font-semibold text-slate-700">
                        {c.case_id}
                      </td>
                      <td className="py-2.5 px-3 max-w-xs truncate text-slate-800">{c.subject}</td>
                      <td className="py-2.5 px-3">
                        <span className="inline-flex items-center gap-1">
                          {c.category_match ? (
                            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                          ) : (
                            <XCircle className="w-3.5 h-3.5 text-red-500" />
                          )}
                          {c.expected_category} / {c.predicted_category}
                        </span>
                      </td>
                      <td className="py-2.5 px-3">
                        <span className="inline-flex items-center gap-1">
                          {c.priority_match ? (
                            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                          ) : (
                            <XCircle className="w-3.5 h-3.5 text-red-500" />
                          )}
                          {c.expected_priority} / {c.predicted_priority}
                        </span>
                      </td>
                      <td className="py-2.5 px-3">
                        <span className="inline-flex items-center gap-1">
                          {c.sentiment_match ? (
                            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                          ) : (
                            <XCircle className="w-3.5 h-3.5 text-red-500" />
                          )}
                          {c.expected_sentiment} / {c.predicted_sentiment}
                        </span>
                      </td>
                      <td className="py-2.5 px-3 font-mono">
                        {Math.round(c.grounding_score * 100)}%
                      </td>
                      <td className="py-2.5 px-3 font-mono text-slate-500">
                        {c.processing_time_ms}ms
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
