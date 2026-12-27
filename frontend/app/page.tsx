"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  Ticket,
  Clock,
  AlertTriangle,
  CheckCircle2,
  Plus,
  Cpu,
  ArrowRight,
  Sparkles,
} from "lucide-react";
import { api } from "@/services/api";
import type { DashboardStats } from "@/types";
import { PriorityBadge, SentimentBadge, StatusBadge } from "@/components/Badges";
import { CreateTicketModal } from "@/components/CreateTicketModal";

export default function DashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [modalOpen, setModalOpen] = useState(false);

  const load = async () => {
    setLoading(true);
    setError("");
    try {
      const data = await api.getDashboardStats();
      setStats(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load dashboard");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Support Triage Dashboard</h1>
          <p className="text-sm text-slate-500 mt-0.5">
            Real-time overview of incoming tickets, 5-agent AI triage, and human approval queue.
          </p>
        </div>
        <button
          type="button"
          onClick={() => setModalOpen(true)}
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 shadow-sm self-start"
        >
          <Plus className="w-4 h-4" />
          New Support Ticket
        </button>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-red-50 border border-red-200 text-sm text-red-700">
          {error} — Ensure the FastAPI backend is running on port 8000.
        </div>
      )}

      {loading || !stats ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-28 rounded-2xl bg-white border border-slate-200 animate-pulse" />
          ))}
        </div>
      ) : (
        <>
          {/* KPI Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium text-slate-500 uppercase tracking-wider">
                  Total Tickets
                </span>
                <Ticket className="w-4 h-4 text-indigo-600" />
              </div>
              <div className="text-3xl font-bold text-slate-900 mt-2">{stats.total_tickets}</div>
              <div className="text-xs text-slate-500 mt-1">
                {stats.pending_approval_tickets} pending human review
              </div>
            </div>

            <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium text-slate-500 uppercase tracking-wider">
                  Open / In Review
                </span>
                <Clock className="w-4 h-4 text-blue-600" />
              </div>
              <div className="text-3xl font-bold text-slate-900 mt-2">{stats.open_tickets}</div>
              <div className="text-xs text-slate-500 mt-1">Awaiting agent approval</div>
            </div>

            <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium text-slate-500 uppercase tracking-wider">
                  High / Critical Priority
                </span>
                <AlertTriangle className="w-4 h-4 text-orange-600" />
              </div>
              <div className="text-3xl font-bold text-slate-900 mt-2">
                {stats.high_priority_tickets}
              </div>
              <div className="text-xs text-slate-500 mt-1">
                {stats.escalated_tickets} escalated to specialists
              </div>
            </div>

            <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium text-slate-500 uppercase tracking-wider">
                  Resolved / Approved
                </span>
                <CheckCircle2 className="w-4 h-4 text-emerald-600" />
              </div>
              <div className="text-3xl font-bold text-slate-900 mt-2">{stats.resolved_tickets}</div>
              <div className="text-xs text-slate-500 mt-1">Human-verified replies</div>
            </div>
          </div>

          {/* Distributions & AI Processing Stats */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
              <h2 className="text-sm font-semibold text-slate-900 mb-4">Category Distribution</h2>
              <div className="space-y-3">
                {Object.entries(stats.category_distribution).map(([cat, count]) => {
                  const pct = stats.total_tickets ? Math.round((count / stats.total_tickets) * 100) : 0;
                  return (
                    <div key={cat}>
                      <div className="flex justify-between text-xs mb-1">
                        <span className="font-medium text-slate-700">{cat}</span>
                        <span className="text-slate-500">
                          {count} ({pct}%)
                        </span>
                      </div>
                      <div className="h-2 rounded-full bg-slate-100 overflow-hidden">
                        <div
                          className="h-full bg-indigo-600 rounded-full"
                          style={{ width: `${pct}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs">
              <h2 className="text-sm font-semibold text-slate-900 mb-4">Priority Distribution</h2>
              <div className="space-y-3">
                {["Critical", "High", "Medium", "Low"].map((prio) => {
                  const count = stats.priority_distribution[prio] || 0;
                  const pct = stats.total_tickets ? Math.round((count / stats.total_tickets) * 100) : 0;
                  const barColor =
                    prio === "Critical"
                      ? "bg-red-500"
                      : prio === "High"
                      ? "bg-orange-500"
                      : prio === "Medium"
                      ? "bg-amber-500"
                      : "bg-slate-400";
                  return (
                    <div key={prio}>
                      <div className="flex justify-between text-xs mb-1">
                        <span className="font-medium text-slate-700">{prio}</span>
                        <span className="text-slate-500">
                          {count} ({pct}%)
                        </span>
                      </div>
                      <div className="h-2 rounded-full bg-slate-100 overflow-hidden">
                        <div className={`h-full ${barColor} rounded-full`} style={{ width: `${pct}%` }} />
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs flex flex-col justify-between">
              <div>
                <div className="flex items-center gap-2 mb-4">
                  <Cpu className="w-4 h-4 text-indigo-600" />
                  <h2 className="text-sm font-semibold text-slate-900">AI Processing Statistics</h2>
                </div>
                <dl className="space-y-3 text-sm">
                  <div className="flex justify-between">
                    <dt className="text-slate-500">Active Engine</dt>
                    <dd className="font-medium text-slate-900 uppercase">{stats.ai_mode}</dd>
                  </div>
                  <div className="flex justify-between">
                    <dt className="text-slate-500">Model</dt>
                    <dd className="font-mono text-xs text-slate-800">{stats.model_used}</dd>
                  </div>
                  <div className="flex justify-between">
                    <dt className="text-slate-500">Avg Confidence</dt>
                    <dd className="font-semibold text-indigo-600">
                      {Math.round(stats.avg_confidence * 100)}%
                    </dd>
                  </div>
                  <div className="flex justify-between">
                    <dt className="text-slate-500">Avg KB Grounding</dt>
                    <dd className="font-semibold text-emerald-600">
                      {Math.round(stats.avg_grounding_score * 100)}%
                    </dd>
                  </div>
                  <div className="flex justify-between">
                    <dt className="text-slate-500">Avg Triage Latency</dt>
                    <dd className="font-medium text-slate-900">{stats.avg_processing_time_ms} ms</dd>
                  </div>
                </dl>
              </div>
              <Link
                href="/evaluation"
                className="mt-4 inline-flex items-center justify-center gap-1.5 text-xs font-medium text-indigo-600 hover:text-indigo-700"
              >
                <Sparkles className="w-3.5 h-3.5" />
                Run 30-Case Benchmark Evaluation
                <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>
          </div>

          {/* Recent Ticket Activity */}
          <div className="bg-white rounded-2xl border border-slate-200 shadow-xs overflow-hidden">
            <div className="flex items-center justify-between px-5 py-4 border-b border-slate-100">
              <h2 className="text-sm font-semibold text-slate-900">Recent Ticket Activity</h2>
              <Link
                href="/tickets"
                className="text-xs font-medium text-indigo-600 hover:text-indigo-700"
              >
                View all tickets →
              </Link>
            </div>
            <div
              tabIndex={0}
              role="region"
              aria-label="Recent support tickets"
              className="overflow-x-auto"
            >
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="bg-slate-50 border-b border-slate-200 text-xs font-semibold text-slate-600">
                    <th className="py-3 px-4">Ticket</th>
                    <th className="py-3 px-4">Customer</th>
                    <th className="py-3 px-4">Category</th>
                    <th className="py-3 px-4">Priority</th>
                    <th className="py-3 px-4">Sentiment</th>
                    <th className="py-3 px-4">Status</th>
                    <th className="py-3 px-4 text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-sm">
                  {stats.recent_tickets.map((t) => (
                    <tr key={t.id} className="hover:bg-slate-50/80">
                      <td className="py-3 px-4">
                        <div className="font-medium text-slate-900 line-clamp-1">{t.subject}</div>
                        <div className="text-xs text-slate-400 font-mono">{t.ticket_code}</div>
                      </td>
                      <td className="py-3 px-4 text-slate-700">{t.customer_name}</td>
                      <td className="py-3 px-4 text-slate-700">{t.category}</td>
                      <td className="py-3 px-4">
                        <PriorityBadge priority={t.priority} />
                      </td>
                      <td className="py-3 px-4">
                        <SentimentBadge sentiment={t.latest_sentiment} />
                      </td>
                      <td className="py-3 px-4">
                        <StatusBadge status={t.status} />
                      </td>
                      <td className="py-3 px-4 text-right">
                        <Link
                          href={`/tickets/${t.id}`}
                          className="text-xs font-medium text-indigo-600 hover:text-indigo-800"
                        >
                          Review →
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}

      <CreateTicketModal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        onCreated={() => load()}
      />
    </div>
  );
}
