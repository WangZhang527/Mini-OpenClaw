"use client";

import { SendHorizonal, Sparkles, Command } from "lucide-react";
import { useState } from "react";

export function ChatInput({
  disabled,
  onSend
}: {
  disabled: boolean;
  onSend: (value: string) => Promise<void>;
}) {
  const [value, setValue] = useState("");
  const [isFocused, setIsFocused] = useState(false);

  return (
    <div className="panel rounded-[24px] p-4">
      <textarea
        className="min-h-24 w-full resize-none rounded-[20px] border bg-white px-5 py-4 text-[15px] leading-relaxed text-[#1e293b] outline-none transition-all duration-300 placeholder:text-[rgba(30,41,59,0.4)]"
        style={{
          borderColor: isFocused ? '#6366f1' : 'rgba(148,163,184,0.2)',
          boxShadow: isFocused ? '0 0 0 4px rgba(99,102,241,0.1)' : 'none'
        }}
        onChange={(event) => setValue(event.target.value)}
        onFocus={() => setIsFocused(true)}
        onBlur={() => setIsFocused(false)}
        onKeyDown={(event) => {
          if ((event.metaKey || event.ctrlKey) && event.key === "Enter") {
            event.preventDefault();
            const nextValue = value.trim();
            if (!nextValue) {
              return;
            }
            void onSend(nextValue);
            setValue("");
          }
        }}
        placeholder="输入你的问题，Cmd/Ctrl + Enter 发送"
        value={value}
      />
      <div className="mt-3 flex items-center justify-between">
        <div className="flex items-center gap-4 text-xs text-[rgba(30,41,59,0.5)]">
          <span className="flex items-center gap-1.5">
            <Sparkles size={14} className="text-[#6366f1]" />
            支持工具调用、Memory 检索
          </span>
          <span className="flex items-center gap-1.5">
            <Command size={12} />
            Enter 发送
          </span>
        </div>
        <button
          className={`btn-primary flex items-center gap-2 px-5 py-2.5 text-sm font-medium ${
            disabled || !value.trim() ? 'opacity-50 cursor-not-allowed' : ''
          }`}
          disabled={disabled || !value.trim()}
          onClick={() => {
            const nextValue = value.trim();
            if (!nextValue) {
              return;
            }
            void onSend(nextValue);
            setValue("");
          }}
          type="button"
        >
          <SendHorizonal size={16} />
          发送
        </button>
      </div>
    </div>
  );
}