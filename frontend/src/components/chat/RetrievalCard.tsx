"use client";

import { Database, BookOpen, Zap } from "lucide-react";

import type { RetrievalResult } from "@/lib/api";

export function RetrievalCard({ results }: { results: RetrievalResult[] }) {
  if (!results.length) {
    return null;
  }

  return (
    <details className="mb-4 rounded-2xl border border-[rgba(99,102,241,0.15)] bg-gradient-to-r from-[#6366f1]/5 to-[#8b5cf6]/5 p-4 transition-all duration-300 hover:border-[rgba(99,102,241,0.25)]">
      <summary className="flex cursor-pointer list-none items-center gap-2 text-sm font-medium text-[#6366f6]">
        <Database size={16} />
        <span>检索到 {results.length} 条 Memory 片段</span>
        <Zap size={14} className="ml-auto text-[#06b6d4]" />
      </summary>
      <div className="mt-3 space-y-3">
        {results.map((item, index) => (
          <div
            className="rounded-xl border border-[rgba(99,102,241,0.1)] bg-white/80 p-3 transition-all duration-200 hover:border-[rgba(99,102,241,0.2)]"
            key={`${item.source}-${index}`}
          >
            <div className="mb-2 flex items-center justify-between text-xs">
              <span className="flex items-center gap-1 text-[rgba(30,41,59,0.5)]">
                <BookOpen size={12} />
                {item.source}
              </span>
              <span className="rounded-full bg-[#6366f1]/10 px-2 py-0.5 font-mono text-[#6366f1]">
                {item.score.toFixed(3)}
              </span>
            </div>
            <p className="text-sm leading-relaxed text-[#1e293b]">{item.text}</p>
          </div>
        ))}
      </div>
    </details>
  );
}