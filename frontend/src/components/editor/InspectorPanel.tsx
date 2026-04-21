"use client";

import Editor from "@monaco-editor/react";
import { Save, X, FileCode, BookOpen, MessageSquare } from "lucide-react";

import { useAppStore } from "@/lib/store";

function getFileIcon(path: string) {
  if (path.includes("MEMORY")) return <BookOpen size={12} />;
  if (path.includes("SKILL")) return <FileCode size={12} />;
  return <MessageSquare size={12} />;
}

export function InspectorPanel({ onClose }: { onClose?: () => void }) {
  const {
    editableFiles,
    inspectorPath,
    inspectorContent,
    inspectorDirty,
    loadInspectorFile,
    updateInspectorContent,
    saveInspector
  } = useAppStore();

  return (
    <aside className="panel flex h-full flex-col rounded-[24px] p-4">
      {/* 头部 */}
      <div className="mb-4 flex items-center justify-between">
        <div>
          <p className="text-xs font-medium uppercase tracking-widest text-[rgba(30,41,59,0.5)]">
            Inspector
          </p>
          <h2 className="text-base font-semibold text-[#1e293b]">Memory / Skills / Prompt</h2>
        </div>
        <div className="flex items-center gap-2">
          <button
            className={`flex items-center gap-2 rounded-xl px-4 py-2 text-sm font-medium transition-all duration-200 ${
              inspectorDirty
                ? "bg-gradient-to-r from-[#6366f1] to-[#8b5cf6] text-white shadow-lg shadow-indigo-500/20"
                : "bg-[#f1f5f9] text-[rgba(30,41,59,0.6)]"
            }`}
            onClick={() => void saveInspector()}
            type="button"
          >
            <Save size={16} />
            {inspectorDirty ? "保存修改" : "已同步"}
          </button>
          {onClose && (
            <button
              className="flex h-9 w-9 items-center justify-center rounded-xl border border-[rgba(148,163,184,0.2)] bg-white text-[rgba(30,41,59,0.6)] transition-all duration-200 hover:border-[#6366f1] hover:text-[#6366f1]"
              onClick={onClose}
              type="button"
            >
              <X size={16} />
            </button>
          )}
        </div>
      </div>

      {/* 文件标签 */}
      <div className="mb-4 flex flex-wrap gap-2">
        {editableFiles.map((path) => (
          <button
            className={`flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium transition-all duration-200 ${
              path === inspectorPath
                ? "bg-gradient-to-r from-[#6366f1] to-[#8b5cf6] text-white shadow-md shadow-indigo-500/20"
                : "border border-[rgba(148,163,184,0.2)] bg-white/80 text-[rgba(30,41,59,0.6)] hover:border-[#6366f1]/30 hover:bg-[#6366f1]/5"
            }`}
            key={path}
            onClick={() => void loadInspectorFile(path)}
            type="button"
          >
            {getFileIcon(path)}
            <span className="max-w-[120px] truncate">{path.split("/").pop()}</span>
          </button>
        ))}
      </div>

      {/* 编辑器 */}
      <div className="flex-1 overflow-hidden rounded-[20px] border border-[rgba(148,163,184,0.15)] bg-white">
        <Editor
          defaultLanguage="markdown"
          height="100%"
          onChange={(value) => updateInspectorContent(value ?? "")}
          options={{
            fontFamily: "'JetBrains Mono', 'Fira Code', monospace",
            fontSize: 13,
            minimap: { enabled: false },
            scrollBeyondLastLine: false,
            wordWrap: "on",
            lineNumbers: "on",
            renderLineHighlight: "line",
            padding: { top: 16 },
          }}
          path={inspectorPath}
          theme="vs-light"
          value={inspectorContent}
        />
      </div>
    </aside>
  );
}