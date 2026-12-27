"use client";

import React, { useEffect, useState } from "react";
import { BookOpen, Search, Plus, Shield } from "lucide-react";
import { api } from "@/services/api";
import type { GroundedSource, KnowledgeDoc } from "@/types";

export default function KnowledgeBasePage() {
  const [docs, setDocs] = useState<KnowledgeDoc[]>([]);
  const [query, setQuery] = useState("");
  const [searchResults, setSearchResults] = useState<GroundedSource[] | null>(null);
  const [showAdd, setShowAdd] = useState(false);

  const [docCode, setDocCode] = useState("");
  const [title, setTitle] = useState("");
  const [category, setCategory] = useState("Technical Issue");
  const [content, setContent] = useState("");
  const [isPolicy, setIsPolicy] = useState(false);

  const loadDocs = async () => {
    const data = await api.listKnowledge();
    setDocs(data);
  };

  useEffect(() => {
    loadDocs();
  }, []);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) {
      setSearchResults(null);
      return;
    }
    const res = await api.searchKnowledge(query);
    setSearchResults(res);
  };

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.createKnowledge({
      doc_code: docCode,
      title,
      category,
      content,
      tags: title.toLowerCase().split(/\s+/).slice(0, 5),
      is_policy: isPolicy,
    });
    setDocCode("");
    setTitle("");
    setContent("");
    setShowAdd(false);
    loadDocs();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Support Knowledge Base</h1>
          <p className="text-sm text-slate-500 mt-0.5">
            Troubleshooting guides and official company policies used for grounded AI responses.
          </p>
        </div>
        <button
          type="button"
          onClick={() => setShowAdd(!showAdd)}
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 self-start"
        >
          <Plus className="w-4 h-4" />
          Add KB Document
        </button>
      </div>

      {/* Live Retrieval Test */}
      <form
        onSubmit={handleSearch}
        className="bg-white rounded-2xl border border-slate-200 p-4 flex flex-col sm:flex-row gap-3"
      >
        <div className="flex-1 relative">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Test knowledge retrieval (e.g., duplicate charge, 2FA lockout, 500 error)..."
            className="w-full pl-9 pr-3 py-2 rounded-xl border border-slate-300 text-sm"
          />
        </div>
        <button
          type="submit"
          className="px-4 py-2 rounded-xl bg-slate-900 text-white text-sm font-medium hover:bg-slate-800"
        >
          Test Retrieval
        </button>
        {searchResults && (
          <button
            type="button"
            onClick={() => {
              setQuery("");
              setSearchResults(null);
            }}
            className="px-3 py-2 rounded-xl border border-slate-300 text-sm text-slate-600"
          >
            Clear
          </button>
        )}
      </form>

      {searchResults && (
        <div className="bg-indigo-50/70 rounded-2xl border border-indigo-200 p-5 space-y-3">
          <h2 className="text-sm font-semibold text-indigo-950">
            Top Retrieved Sources ({searchResults.length})
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {searchResults.map((r) => (
              <div key={r.doc_code} className="bg-white p-4 rounded-xl border border-indigo-100">
                <div className="flex justify-between text-xs mb-1">
                  <span className="font-mono font-semibold text-indigo-700">{r.doc_code}</span>
                  <span className="text-slate-500">
                    Relevance: {Math.round(r.relevance_score * 100)}%
                  </span>
                </div>
                <div className="text-sm font-semibold text-slate-900">{r.title}</div>
                <p className="text-xs text-slate-600 mt-1">{r.snippet}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {showAdd && (
        <form
          onSubmit={handleAdd}
          className="bg-white rounded-2xl border border-slate-200 p-5 space-y-4"
        >
          <h2 className="text-sm font-semibold text-slate-900">New Knowledge Document</h2>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <input
              type="text"
              required
              placeholder="Code (e.g., KB-TECH-003)"
              value={docCode}
              onChange={(e) => setDocCode(e.target.value)}
              className="px-3 py-2 rounded-lg border border-slate-300 text-sm"
            />
            <input
              type="text"
              required
              placeholder="Document Title"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="px-3 py-2 rounded-lg border border-slate-300 text-sm"
            />
            <select
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              className="px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white"
            >
              <option value="Technical Issue">Technical Issue</option>
              <option value="Billing">Billing</option>
              <option value="Account Access">Account Access</option>
              <option value="Refund">Refund</option>
              <option value="General Inquiry">General Inquiry</option>
              <option value="Other">Other</option>
            </select>
          </div>
          <textarea
            required
            rows={3}
            placeholder="Troubleshooting steps or official policy content..."
            value={content}
            onChange={(e) => setContent(e.target.value)}
            className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
          />
          <div className="flex items-center justify-between">
            <label className="inline-flex items-center gap-2 text-xs font-medium text-slate-700">
              <input
                type="checkbox"
                checked={isPolicy}
                onChange={(e) => setIsPolicy(e.target.checked)}
              />
              Mark as Official Support Policy
            </label>
            <button
              type="submit"
              className="px-4 py-2 rounded-xl bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700"
            >
              Save Document
            </button>
          </div>
        </form>
      )}

      {/* Document Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {docs.map((doc) => (
          <div
            key={doc.id}
            className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs space-y-2.5"
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                {doc.is_policy ? (
                  <Shield className="w-4 h-4 text-rose-600" />
                ) : (
                  <BookOpen className="w-4 h-4 text-indigo-600" />
                )}
                <span className="font-mono text-xs font-semibold text-indigo-700">
                  {doc.doc_code}
                </span>
                {doc.is_policy && (
                  <span className="text-[10px] px-2 py-0.5 rounded-full bg-rose-50 text-rose-700 border border-rose-200 font-semibold">
                    POLICY
                  </span>
                )}
              </div>
              <span className="text-xs text-slate-500">{doc.category}</span>
            </div>
            <h3 className="text-sm font-semibold text-slate-900">{doc.title}</h3>
            <p className="text-xs text-slate-600 leading-relaxed">{doc.content}</p>
            <div className="flex flex-wrap gap-1.5 pt-1">
              {doc.tags.map((tag) => (
                <span
                  key={tag}
                  className="text-[11px] px-2 py-0.5 rounded-md bg-slate-100 text-slate-600"
                >
                  #{tag}
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
