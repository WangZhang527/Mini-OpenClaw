"use client";

import { MessageSquare, Plus, Trash2, Clock, Hash } from "lucide-react";

import { useAppStore } from "@/lib/store";

function preview(text: string) {
  return text.length > 60 ? `${text.slice(0, 60)}...` : text;
}

function formatDate(timestamp: number) {
  const date = new Date(timestamp * 1000);
  const now = new Date();
  const diff = now.getTime() - date.getTime();
  const days = Math.floor(diff / (1000 * 60 * 60 * 24));

  if (days === 0) return "今天";
  if (days === 1) return "昨天";
  if (days < 7) return `${days}天前`;
  return date.toLocaleDateString("zh-CN", { month: "short", day: "numeric" });
}

export function Sidebar() {
  const {
    sessions,
    currentSessionId,
    selectSession,
    createNewSession,
    removeSession,
    messages
  } = useAppStore();

  return (
    <aside className="panel flex h-full flex-col rounded-[24px] p-4">
      {/* 标题区 */}
      <div className="mb-4 flex items-center justify-between">
        <div>
          <p className="text-xs font-medium uppercase tracking-widest text-[rgba(30,41,59,0.5)]">
            对话
          </p>
          <h2 className="text-base font-semibold text-[#1e293b]">会话列表</h2>
        </div>
        <button
          className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-[#6366f1] to-[#8b5cf6] text-white shadow-lg shadow-indigo-500/20 transition-all duration-300 hover:scale-105 hover:shadow-indigo-500/30"
          onClick={() => void createNewSession()}
          type="button"
        >
          <Plus size={18} />
        </button>
      </div>

      {/* 会话列表 */}
      <div className="space-y-2 overflow-y-auto pr-1">
        {sessions.map((session, index) => (
          <div
            className={`session-item ${
              session.id === currentSessionId ? "active" : ""
            }`}
            key={session.id}
            style={{ animationDelay: `${index * 50}ms` }}
          >
            <button
              className="w-full text-left"
              onClick={() => void selectSession(session.id)}
              type="button"
            >
              <div className="flex items-start justify-between gap-2">
                <div className="min-w-0 flex-1">
                  <p className="font-medium text-[#1e293b] truncate">{session.title}</p>
                  <div className="mt-1.5 flex items-center gap-3 text-xs text-[rgba(30,41,59,0.5)]">
                    <span className="flex items-center gap-1">
                      <MessageSquare size={12} />
                      {session.message_count} 条
                    </span>
                    <span className="flex items-center gap-1">
                      <Clock size={12} />
                      {formatDate(session.updated_at)}
                    </span>
                  </div>
                </div>
              </div>
            </button>
            <button
              className="mt-3 flex items-center gap-1.5 text-xs text-[#ef4444] opacity-0 transition-opacity duration-200 hover:opacity-100"
              onClick={(e) => {
                e.stopPropagation();
                void removeSession(session.id);
              }}
              type="button"
            >
              <Trash2 size={12} />
              删除
            </button>
          </div>
        ))}

        {sessions.length === 0 && (
          <div className="flex flex-col items-center justify-center py-12 text-center">
            <div className="mb-3 rounded-full bg-[#6366f1]/10 p-4">
              <MessageSquare size={24} className="text-[#6366f1]" />
            </div>
            <p className="text-sm text-[rgba(30,41,59,0.5)]">暂无会话</p>
            <p className="mt-1 text-xs text-[rgba(30,41,59,0.4)]">点击右上角创建新会话</p>
          </div>
        )}
      </div>

      {/* 原始消息区域 */}
      <div className="mt-4 flex min-h-0 flex-1 flex-col rounded-[20px] border border-[rgba(148,163,184,0.15)] bg-white/60 p-3">
        <div className="flex items-center gap-2 pb-2">
          <Hash size={14} className="text-[rgba(30,41,59,0.4)]" />
          <p className="text-xs font-medium uppercase tracking-widest text-[rgba(30,41,59,0.5)]">
            原始消息
          </p>
        </div>
        <div className="mt-2 space-y-2 overflow-y-auto pr-1">
          {messages.map((message, index) => (
            <div
              className="rounded-xl border border-[rgba(148,163,184,0.12)] bg-white/80 px-3 py-2 transition-all duration-200 hover:border-[#6366f1]/20"
              key={message.id}
              style={{ animationDelay: `${index * 30}ms` }}
            >
              <div className="mb-1 flex items-center justify-between text-xs uppercase tracking-wider text-[rgba(30,41,59,0.4)]">
                <span className={`font-medium ${
                  message.role === 'user' ? 'text-[#6366f1]' : 'text-[#8b5cf6]'
                }`}>
                  {message.role}
                </span>
                <span>{message.toolCalls.length} tools</span>
              </div>
              <p className="text-sm text-[rgba(30,41,59,0.6)] line-clamp-2">
                {preview(message.content)}
              </p>
            </div>
          ))}

          {messages.length === 0 && (
            <div className="flex h-20 items-center justify-center">
              <p className="text-xs text-[rgba(30,41,59,0.4)]">等待消息...</p>
            </div>
          )}
        </div>
      </div>
    </aside>
  );
}