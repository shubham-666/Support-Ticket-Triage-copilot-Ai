"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Ticket,
  Cpu,
  BookOpen,
  BarChart3,
  Settings,
  Menu,
  X,
  ShieldCheck,
} from "lucide-react";
import { api } from "@/services/api";

const NAV_ITEMS = [
  { href: "/", label: "Dashboard", icon: LayoutDashboard },
  { href: "/tickets", label: "All Tickets", icon: Ticket },
  { href: "/analysis", label: "AI Analysis", icon: Cpu },
  { href: "/knowledge", label: "Knowledge Base", icon: BookOpen },
  { href: "/evaluation", label: "Evaluation", icon: BarChart3 },
  { href: "/settings", label: "Settings", icon: Settings },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [aiMode, setAiMode] = useState<string>("mock");

  useEffect(() => {
    api
      .getSettings()
      .then((s) => setAiMode(s.effective_ai_mode))
      .catch(() => setAiMode("mock"));
  }, [pathname]);

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 flex flex-col lg:flex-row">
      {/* Mobile header */}
      <header className="lg:hidden flex items-center justify-between px-4 py-3 bg-white border-b border-slate-200 sticky top-0 z-30">
        <Link href="/" className="flex items-center gap-2.5 font-semibold text-slate-900">
          <div className="w-8 h-8 rounded-lg bg-indigo-600 text-white flex items-center justify-center">
            <ShieldCheck className="w-5 h-5" />
          </div>
          <span>Triage Copilot</span>
        </Link>
        <button
          type="button"
          onClick={() => setMobileOpen(!mobileOpen)}
          className="p-2 rounded-lg text-slate-600 hover:bg-slate-100"
          aria-label="Toggle navigation menu"
          aria-expanded={mobileOpen}
        >
          {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
        </button>
      </header>

      {/* Sidebar */}
      <aside
        className={`${
          mobileOpen ? "block" : "hidden"
        } lg:block lg:w-64 lg:shrink-0 bg-white border-r border-slate-200 lg:sticky lg:top-0 lg:h-screen flex flex-col justify-between z-20`}
      >
        <div className="p-5">
          <Link href="/" className="hidden lg:flex items-center gap-3 mb-7">
            <div className="w-9 h-9 rounded-xl bg-indigo-600 text-white flex items-center justify-center shadow-sm">
              <ShieldCheck className="w-5 h-5" />
            </div>
            <div>
              <div className="text-sm font-bold text-slate-900 leading-tight">
                Support Triage
              </div>
              <div className="text-xs text-slate-500">Giftabled Copilot</div>
            </div>
          </Link>

          <nav aria-label="Primary" className="space-y-1">
            {NAV_ITEMS.map((item) => {
              const Icon = item.icon;
              const active =
                item.href === "/"
                  ? pathname === "/"
                  : pathname.startsWith(item.href);
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  onClick={() => setMobileOpen(false)}
                  aria-current={active ? "page" : undefined}
                  className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-colors ${
                    active
                      ? "bg-indigo-50 text-indigo-700"
                      : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                  }`}
                >
                  <Icon className={`w-4 h-4 ${active ? "text-indigo-600" : "text-slate-400"}`} />
                  {item.label}
                </Link>
              );
            })}
          </nav>
        </div>

        <div className="p-4 m-4 rounded-xl bg-slate-50 border border-slate-200">
          <div className="text-xs font-medium text-slate-500 mb-1">AI Engine Status</div>
          <div className="flex items-center gap-2">
            <span
              className={`w-2 h-2 rounded-full ${
                aiMode === "openai" ? "bg-emerald-500" : "bg-amber-500"
              }`}
            />
            <span className="text-xs font-semibold text-slate-800 uppercase tracking-wide">
              {aiMode === "openai" ? "OpenAI Live Mode" : "Mock Mode (Local)"}
            </span>
          </div>
          <p className="text-[11px] text-slate-500 mt-1">
            Human-in-the-loop required before sending replies.
          </p>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 min-w-0 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto">
        {children}
      </main>
    </div>
  );
}
