"use client";

import { TerminalSquare, Wrench, ArrowRight } from "lucide-react";

import type { ToolCall } from "@/lib/api";

export function ThoughtChain({ toolCalls }: { toolCalls: ToolCall[] }) {
  if (!toolCalls.length) {
    return null;
  }

  const toolNames = Array.from(new Set(toolCalls.map(tc => tc.tool))).join(", ");

  return (
    <details className="mb-4 rounded-2xl border border-[rgba(245,158,11,0.2)] bg-gradient-to-r from-[#f59e0b]/5 to-[#ef4444]/5 p-4 transition-all duration-300 hover:border-[rgba(245,158,11,0.35)]">
      <summary className="flex cursor-pointer list-none items-center gap-2 text-sm font-medium text-[#f59e0b] outline-none">
        <TerminalSquare size={16} />
        <span>工具调用 {toolCalls.length} 次</span>
        {toolNames && <span className="text-[11px] opacity-70 font-normal ml-1">({toolNames})</span>}
      </summary>
      <div className="mt-3 space-y-3">
        {toolCalls.map((toolCall, index) => (
          <div
            className="rounded-xl border border-[rgba(245,158,11,0.15)] bg-white/80 p-3 transition-all duration-200 hover:border-[rgba(245,158,11,0.25)]"
            key={`${toolCall.tool}-${index}`}
          >
            <div className="mb-2 flex items-center gap-2 text-sm font-medium">
              <Wrench size={14} className="text-[#f59e0b]" />
              <span className="text-[#1e293b]">{toolCall.tool}</span>
              {index < toolCalls.length - 1 && (
                <ArrowRight size={12} className="ml-auto text-[rgba(245,158,11,0.4)]" />
              )}
            </div>
            <div className="space-y-2 text-xs">
              {toolCall.input && (
                <div className="rounded-lg bg-[#f8fafc] p-3">
                  <div className="mb-1 font-medium text-[rgba(30,41,59,0.6)]">Input</div>
                  <pre className="font-mono whitespace-pre-wrap break-all text-[rgba(30,41,59,0.8)]">{toolCall.input}</pre>
                </div>
              )}
              {toolCall.output && (
                <div className="rounded-lg bg-[#f8fafc] p-3">
                  <div className="mb-1 font-medium text-[rgba(30,41,59,0.6)]">Output</div>
                  <div className="font-mono whitespace-pre-wrap break-all max-h-60 overflow-y-auto text-[rgba(30,41,59,0.8)]">{toolCall.output}</div>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </details>
  );
}