"use client";

import React, { useEffect, useState } from "react";
import { Save, ShieldCheck } from "lucide-react";
import { api } from "@/services/api";
import type { RuntimeSettings } from "@/types";

export default function SettingsPage() {
  const [settings, setSettings] = useState<RuntimeSettings | null>(null);
  const [aiMode, setAiMode] = useState("auto");
  const [model, setModel] = useState("gpt-4o-mini");
  const [threshold, setThreshold] = useState(0.7);
  const [savedMsg, setSavedMsg] = useState("");

  useEffect(() => {
    api.getSettings().then((s) => {
      setSettings(s);
      setAiMode(s.ai_mode);
      setModel(s.openai_model);
      setThreshold(s.confidence_threshold);
    });
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavedMsg("");
    const updated = await api.updateSettings({
      ai_mode: aiMode,
      openai_model: model,
      confidence_threshold: threshold,
    });
    setSettings(updated);
    setSavedMsg("Runtime settings updated.");
  };

  return (
    <div className="space-y-6 max-w-2xl">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Copilot Settings &amp; Safety</h1>
        <p className="text-sm text-slate-500 mt-0.5">
          Configure AI execution mode, OpenAI model selection, and confidence escalation thresholds.
        </p>
      </div>

      {savedMsg && (
        <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-sm text-emerald-800">
          {savedMsg}
        </div>
      )}

      {settings && (
        <form
          onSubmit={handleSave}
          className="bg-white rounded-2xl border border-slate-200 p-6 shadow-xs space-y-5"
        >
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 flex items-center justify-between">
            <div>
              <div className="text-xs font-medium text-slate-500">Effective AI Mode</div>
              <div className="text-sm font-bold text-slate-900 uppercase mt-0.5">
                {settings.effective_ai_mode}
              </div>
            </div>
            <div className="text-right">
              <div className="text-xs font-medium text-slate-500">OpenAI API Key</div>
              <div className="text-xs font-semibold mt-0.5">
                {settings.openai_key_configured ? (
                  <span className="text-emerald-700">Configured in Backend .env</span>
                ) : (
                  <span className="text-amber-700">Not Set (Using Local Mock Mode)</span>
                )}
              </div>
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">
              AI Execution Mode
            </label>
            <select
              value={aiMode}
              onChange={(e) => setAiMode(e.target.value)}
              className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm bg-white"
            >
              <option value="auto">Auto (OpenAI if key present, else Mock)</option>
              <option value="mock">Mock Mode (Deterministic Local Testing)</option>
              <option value="openai">OpenAI Live Mode (Requires OPENAI_API_KEY)</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">
              OpenAI Model Name
            </label>
            <input
              type="text"
              value={model}
              onChange={(e) => setModel(e.target.value)}
              className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm font-mono"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">
              Low-Confidence Escalation Threshold ({Math.round(threshold * 100)}%)
            </label>
            <input
              type="range"
              min={0.4}
              max={0.95}
              step={0.05}
              value={threshold}
              onChange={(e) => setThreshold(parseFloat(e.target.value))}
              className="w-full"
            />
          </div>

          <div className="p-3.5 rounded-xl bg-indigo-50 border border-indigo-100 flex items-start gap-2.5 text-xs text-indigo-900">
            <ShieldCheck className="w-4 h-4 text-indigo-600 shrink-0 mt-0.5" />
            <div>
              <strong>Security Guarantee:</strong> API keys are stored strictly in backend
              environment variables and are never exposed to the browser. Timeout:{" "}
              {settings.ai_timeout_seconds}s, Max Retries: {settings.ai_max_retries}.
            </div>
          </div>

          <button
            type="submit"
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700"
          >
            <Save className="w-4 h-4" />
            Save Settings
          </button>
        </form>
      )}
    </div>
  );
}
