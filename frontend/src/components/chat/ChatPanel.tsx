"use client";

import { useEffect, useRef } from "react";
import { MessageCircle, Zap, Sparkles } from "lucide-react";

import { ChatInput } from "@/components/chat/ChatInput";
import { ChatMessage } from "@/components/chat/ChatMessage";
import { useAppStore } from "@/lib/store";

export function ChatPanel() {
  const { messages, sendMessage, isStreaming, tokenStats } = useAppStore();
  const endRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  return (
    <section className="flex h-full min-w-0 flex-1 flex-col gap-4">
      {/* 顶部信息栏 */}
      <div className="panel flex items-center justify-between rounded-[24px] px-5 py-3.5">
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-gradient-to-br from-[#6366f1]/10 to-[#06b6d4]/10 text-[#6366f1]">
            <MessageCircle size={18} />
          </div>
          <div>
            <p className="text-xs font-medium uppercase tracking-widest text-[rgba(30,41,59,0.5)]">
              对话
            </p>
            <h2 className="text-base font-semibold text-[#1e293b] tracking-tight">
              实时对话与工具回放
            </h2>
          </div>
        </div>
        <div className="flex items-center gap-2 rounded-lg bg-[#f1f5f9] px-3 py-1.5">
          <Zap size={14} className="text-[#6366f1]" />
          <span className="font-mono text-sm font-medium text-[rgba(30,41,59,0.7)]">
            {tokenStats ? `${tokenStats.total_tokens} tokens` : "等待中..."}
          </span>
        </div>
      </div>

      {/* 消息区域 */}
      <div className="panel flex min-h-0 flex-1 flex-col rounded-[28px] p-6">
        <div className="flex-1 space-y-4 overflow-y-auto pr-2">
          {!messages.length && (
            <div className="flex h-full flex-col items-center justify-center rounded-[24px] border-2 border-dashed border-[rgba(99,102,241,0.2)] bg-gradient-to-br from-[#6366f1]/3 to-[#8b5cf6]/3 p-10 text-center">
              <div className="mb-5 flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br from-[#6366f1] to-[#8b5cf6] text-white shadow-xl shadow-indigo-500/30">
                <Sparkles size={32} />
              </div>
              <p className="text-xs font-medium uppercase tracking-widest text-[rgba(30,41,59,0.5)]">
                Ready
              </p>
              <h3 className="mt-3 text-2xl font-semibold text-[#1e293b] tracking-tight">
                一个本地、透明、文件驱动的 Agent 工作台
              </h3>
              <p className="mt-4 max-w-md text-[rgba(30,41,59,0.6)]">
                你可以直接提问，也可以在右侧编辑 Memory、Skills 和 Workspace 文件。
                所有系统提示、会话和工具执行都可追踪。
              </p>
            </div>
          )}

          {messages.map((message, index) => (
            <div
              key={message.id}
              className="message-enter"
              style={{ animationDelay: `${index * 50}ms` }}
            >
              <ChatMessage
                content={message.content}
                role={message.role}
                toolCalls={message.toolCalls}
                retrievals={message.retrievals}
              />
            </div>
          ))}
          <div ref={endRef} />
        </div>
      </div>

      <ChatInput disabled={isStreaming} onSend={sendMessage} />
    </section>
  );
}