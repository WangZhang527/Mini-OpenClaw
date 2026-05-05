"""通过 LangGraph StateGraph 按配置创建 Agent（checkpointer、tools、prompt、guardian）。"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Any, TypedDict

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import SystemMessage
from langchain_core.tools import BaseTool
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

from graph.guardian import guardian_node
from graph.checkpointer import get_checkpointer
from service.prompt_builder import build_system_prompt
from graph.llm import build_llm_config_from_settings, get_llm

# 默认：消息数达到 50 触发压缩，保留最近 20 条
DEFAULT_SUMMARIZATION_TRIGGER_MESSAGES = 50
DEFAULT_SUMMARIZATION_KEEP_MESSAGES = 20


def _summarization_trigger_messages() -> int:
    v = os.getenv("SUMMARIZATION_TRIGGER_MESSAGES", "").strip()
    if not v:
        return DEFAULT_SUMMARIZATION_TRIGGER_MESSAGES
    try:
        return max(1, int(v))
    except ValueError:
        return DEFAULT_SUMMARIZATION_TRIGGER_MESSAGES


def _summarization_keep_messages() -> int:
    v = os.getenv("SUMMARIZATION_KEEP_MESSAGES", "").strip()
    if not v:
        return DEFAULT_SUMMARIZATION_KEEP_MESSAGES
    try:
        return max(1, int(v))
    except ValueError:
        return DEFAULT_SUMMARIZATION_KEEP_MESSAGES


class AgentState(TypedDict):
    """LangGraph agent state schema。"""
    messages: Annotated[list, add_messages]
    guardian_blocked: bool


@dataclass
class AgentConfig:
    """Agent 构建所需配置。"""

    llm: BaseChatModel
    tools: list[BaseTool]
    system_prompt: str
    checkpointer: Any | None = None
    guardian_enabled: bool = True
    use_summarization: bool = False
    summarization_trigger_messages: int = DEFAULT_SUMMARIZATION_TRIGGER_MESSAGES
    summarization_keep_messages: int = DEFAULT_SUMMARIZATION_KEEP_MESSAGES


def build_agent_config(
    base_dir: Path,
    tools: list[BaseTool],
    *,
    use_checkpointer: bool = True,
    use_summarization: bool | None = None,
) -> AgentConfig:
    """从当前运行配置与 base_dir、tools 构建 AgentConfig。"""
    from config import get_settings

    settings = get_settings()
    prompt = build_system_prompt(base_dir) if base_dir else ""
    llm = get_llm(build_llm_config_from_settings(settings, temperature=0.0, streaming=True))
    checkpointer = get_checkpointer() if use_checkpointer else None
    if use_summarization is None:
        use_summarization = os.getenv("SUMMARIZATION_ENABLED", "false").strip().lower() in ("true", "1", "yes")
    return AgentConfig(
        llm=llm,
        tools=tools,
        system_prompt=prompt,
        checkpointer=checkpointer,
        guardian_enabled=settings.guardian_enabled,
        use_summarization=use_summarization,
        summarization_trigger_messages=_summarization_trigger_messages(),
        summarization_keep_messages=_summarization_keep_messages(),
    )


def _should_continue_after_guardian(state: AgentState) -> str:
    """Guardian 节点之后的条件路由。"""
    if state.get("guardian_blocked"):
        return END
    return "agent"


def _should_continue_after_agent(state: AgentState) -> str:
    """Agent 节点之后的条件路由：有 tool_calls 则走 tools，否则结束。"""
    messages = state.get("messages", [])
    if not messages:
        return END
    last_message = messages[-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    return END


def create_agent_from_config(config: AgentConfig) -> Any:
    """根据 AgentConfig 创建 LangGraph StateGraph agent。"""

    # 构建绑定了 tools 的 LLM
    model_with_tools = config.llm.bind_tools(config.tools)

    # Agent 节点：注入 system prompt + 调用 LLM
    def agent_node(state: AgentState) -> dict[str, Any]:
        messages = state.get("messages", [])
        # 每次调用都注入 system prompt（放在最前面）
        full_messages = [SystemMessage(content=config.system_prompt)] + list(messages)
        response = model_with_tools.invoke(full_messages)
        return {"messages": [response]}

    # 构建 StateGraph
    graph = StateGraph(AgentState)

    # 添加节点
    graph.add_node("guardian", guardian_node)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(config.tools))

    # 设置入口
    graph.set_entry_point("guardian")

    # Guardian → 条件路由 → agent 或 END
    graph.add_conditional_edges(
        "guardian",
        _should_continue_after_guardian,
        {"agent": "agent", END: END},
    )

    # Agent → 条件路由 → tools 或 END
    graph.add_conditional_edges(
        "agent",
        _should_continue_after_agent,
        {"tools": "tools", END: END},
    )

    # Tools → 回到 agent
    graph.add_edge("tools", "agent")

    # 编译，附带 checkpointer
    compile_kwargs: dict[str, Any] = {}
    if config.checkpointer is not None:
        compile_kwargs["checkpointer"] = config.checkpointer

    return graph.compile(**compile_kwargs)


def get_graph() -> Any:
    """LangGraph Studio 入口：返回用默认配置编译的 graph。"""
    from config import get_settings
    from tools import get_all_tools

    settings = get_settings()
    base_dir = Path(settings.backend_dir)
    tools = get_all_tools(base_dir)
    config = build_agent_config(base_dir, tools, use_checkpointer=False)
    return create_agent_from_config(config)
