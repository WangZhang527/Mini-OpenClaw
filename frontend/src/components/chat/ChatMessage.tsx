"use client";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Bot, User, Terminal, FileText } from "lucide-react";

import { RetrievalCard } from "@/components/chat/RetrievalCard";
import { ThoughtChain } from "@/components/chat/ThoughtChain";
import type { RetrievalResult, ToolCall } from "@/lib/api";

export function ChatMessage({
  role,
  content,
  toolCalls,
  retrievals
}: {
  role: "user" | "assistant";
  content: string;
  toolCalls: ToolCall[];
  retrievals: RetrievalResult[];
}) {
  const isUser = role === "user";

  return (
    <article
      className={`max-w-[85%] animate-fade-in-up ${
        isUser
          ? "ml-auto"
          : "mr-auto"
      }`}
    >
      {/* 用户消息气泡 */}
      {isUser && (
        <div className="flex items-start justify-end gap-3">
          <div className="rounded-[20px] rounded-br-md bg-gradient-to-br from-[#6366f1] to-[#8b5cf6] px-5 py-3.5 text-white shadow-lg shadow-indigo-500/20">
            <div className="whitespace-pre-wrap leading-relaxed">{content}</div>
          </div>
          <div className="flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-[#6366f1] to-[#8b5cf6] text-white">
            <User size={14} />
          </div>
        </div>
      )}

      {/* AI 消息 */}
      {!isUser && (
        <div className="flex items-start gap-3">
          <div className="flex h-9 w-9 flex-shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-[#06b6d4] to-[#6366f1] text-white shadow-lg shadow-cyan-500/20">
            <Bot size={18} />
          </div>
          <div className="flex-1">
            {/* 检索结果 */}
            {retrievals && retrievals.length > 0 && (
              <RetrievalCard results={retrievals} />
            )}

            {/* 工具调用 */}
            {toolCalls && toolCalls.length > 0 && (
              <ThoughtChain toolCalls={toolCalls} />
            )}

            {/* 消息内容 */}
            {(!toolCalls.length || !toolCalls.some(tc => tc.output.trim() === content.trim())) && (
              content && content.trim() !== "" && (
                <div className="rounded-[20px] rounded-bl-md border border-[rgba(148,163,184,0.15)] bg-white/80 px-5 py-4 shadow-sm">
                  <div className="markdown">
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>
                      {content}
                    </ReactMarkdown>
                  </div>
                </div>
              )
            )}

            {/* 思考中状态 */}
            {(!content || content.trim() === "") && !toolCalls.length && (
              <div className="flex items-center gap-2 text-[rgba(30,41,59,0.5)]">
                <div className="loading-dots">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
                <span className="text-sm">正在思考...</span>
              </div>
            )}
          </div>
        </div>
      )}
    </article>
  );
}