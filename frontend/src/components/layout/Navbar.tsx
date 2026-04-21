"use client";

import { useState, useEffect } from "react";
import { createPortal } from "react-dom";
import { FileStack, Plus, SlidersHorizontal, MessageCircle, Sparkles } from "lucide-react";

import { useAppStore } from "@/lib/store";
import { InspectorPanel } from "@/components/editor/InspectorPanel";

export function Navbar() {
  const [isInspectorOpen, setIsInspectorOpen] = useState(false);
  const [mounted, setMounted] = useState(false);
  const [isHoveringLogo, setIsHoveringLogo] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  const {
    createNewSession,
    ragMode,
    toggleRagMode,
    compressCurrentSession,
    renameCurrentSession,
    sessions,
    currentSessionId
  } = useAppStore();

  const currentTitle =
    sessions.find((session) => session.id === currentSessionId)?.title ?? "新会话";

  return (
    <header className="panel flex items-center justify-between rounded-[24px] px-6 py-4">
      {/* 左侧 Logo 和标题 */}
      <div className="flex items-center gap-4">
        <div
          className="relative flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-br from-[#6366f1] to-[#8b5cf6] text-white shadow-lg shadow-indigo-500/25 transition-all duration-300 hover:scale-105 hover:shadow-indigo-500/40"
          onMouseEnter={() => setIsHoveringLogo(true)}
          onMouseLeave={() => setIsHoveringLogo(false)}
        >
          <Sparkles size={20} className={isHoveringLogo ? "animate-pulse" : ""} />
          {/* 光晕效果 */}
          <div className="absolute inset-0 rounded-xl bg-gradient-to-br from-white/20 to-transparent opacity-0 transition-opacity duration-300 hover:opacity-100" />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-lg font-semibold text-[#1e293b] tracking-tight">
              {currentTitle}
            </h1>
            <button
              className="rounded-lg border border-[rgba(148,163,184,0.2)] px-2.5 py-0.5 text-xs font-medium text-[rgba(30,41,59,0.6)] transition-all duration-200 hover:border-[#6366f1] hover:text-[#6366f1]"
              onClick={() => {
                const next = window.prompt("重命名当前会话", currentTitle);
                if (next) {
                  void renameCurrentSession(next);
                }
              }}
              type="button"
            >
              重命名
            </button>
          </div>
          <p className="mt-0.5 text-xs font-medium tracking-wide text-[rgba(30,41,59,0.5)]">
            Mini-OpenClaw Agent
          </p>
        </div>
      </div>

      {/* 右侧操作按钮 */}
      <div className="flex items-center gap-3">
        <button
          className="btn-secondary flex items-center gap-2"
          onClick={() => void createNewSession()}
          type="button"
        >
          <Plus size={16} />
          <span>新会话</span>
        </button>

        <div className="hidden items-center gap-2 rounded-xl bg-gradient-to-r from-[#6366f1]/8 to-[#8b5cf6]/8 px-4 py-2 text-sm font-medium text-[#6366f1] md:flex">
          <FileStack size={16} />
          <span>File-first Memory</span>
        </div>

        <button
          className="flex h-9 w-9 items-center justify-center rounded-xl border border-[rgba(148,163,184,0.2)] bg-white text-[rgba(30,41,59,0.6)] transition-all duration-200 hover:border-[#6366f1] hover:bg-[#6366f1]/5 hover:text-[#6366f1]"
          onClick={() => setIsInspectorOpen(true)}
          title="Open Inspector"
          type="button"
        >
          <SlidersHorizontal size={16} />
        </button>
      </div>

      {isInspectorOpen && mounted && createPortal(
        <div className="fixed inset-0 z-[9999] flex items-center justify-center">
          <div
            className="absolute inset-0 bg-[rgba(30,41,59,0.3)] backdrop-blur-sm animate-fade-in"
            onClick={() => setIsInspectorOpen(false)}
          />
          <div className="relative z-10 flex h-[80vh] w-[90vw] max-w-4xl flex-col shadow-2xl animate-fade-in-up">
            <InspectorPanel onClose={() => setIsInspectorOpen(false)} />
          </div>
        </div>,
        document.body
      )}
    </header>
  );
}