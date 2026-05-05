from __future__ import annotations

import sys
import types
from types import SimpleNamespace
from typing import Any

import pytest

if "langchain_core.callbacks" not in sys.modules:
    callbacks_mod = types.ModuleType("langchain_core.callbacks")
    callbacks_mod.BaseCallbackHandler = type("BaseCallbackHandler", (), {})
    sys.modules["langchain_core.callbacks"] = callbacks_mod

if "langchain_core.language_models.chat_models" not in sys.modules:
    chat_models_mod = types.ModuleType("langchain_core.language_models.chat_models")
    chat_models_mod.BaseChatModel = type("BaseChatModel", (), {})
    sys.modules["langchain_core.language_models.chat_models"] = chat_models_mod

if "langchain_core.tools" not in sys.modules:
    tools_mod = types.ModuleType("langchain_core.tools")
    tools_mod.BaseTool = type("BaseTool", (), {})
    sys.modules["langchain_core.tools"] = tools_mod

if "langchain_core.messages" not in sys.modules:
    messages_mod = types.ModuleType("langchain_core.messages")

    class _FakeMessage:
        def __init__(self, content=""):
            self.content = content

    messages_mod.AIMessage = type("AIMessage", (_FakeMessage,), {})
    messages_mod.HumanMessage = type("HumanMessage", (_FakeMessage,), {})
    messages_mod.SystemMessage = type("SystemMessage", (_FakeMessage,), {})
    sys.modules["langchain_core.messages"] = messages_mod

if "langgraph.graph" not in sys.modules:
    graph_mod = types.ModuleType("langgraph.graph")

    class _FakeStateGraph:
        def __init__(self, _state_schema):
            self._nodes = {}
            self._edges = {}
            self._conditional_edges = {}
            self._entry_point = None

        def add_node(self, name, func):
            self._nodes[name] = func

        def set_entry_point(self, name):
            self._entry_point = name

        def add_conditional_edges(self, source, condition, mapping):
            self._conditional_edges[source] = (condition, mapping)

        def add_edge(self, source, target):
            self._edges[source] = target

        def compile(self, **kwargs):
            return _FakeCompiledGraph(self, **kwargs)

    class _FakeCompiledGraph:
        def __init__(self, graph, **kwargs):
            self._graph = graph
            self._kwargs = kwargs

    graph_mod.StateGraph = _FakeStateGraph
    graph_mod.END = "__end__"
    sys.modules["langgraph.graph"] = graph_mod

if "langgraph.graph.message" not in sys.modules:
    message_mod = types.ModuleType("langgraph.graph.message")
    message_mod.add_messages = lambda x: x
    sys.modules["langgraph.graph.message"] = message_mod

if "langgraph.prebuilt" not in sys.modules:
    prebuilt_mod = types.ModuleType("langgraph.prebuilt")
    prebuilt_mod.ToolNode = type("ToolNode", (), {"__init__": lambda self, tools: None})
    sys.modules["langgraph.prebuilt"] = prebuilt_mod

if "graph.checkpointer" not in sys.modules:
    checkpointer_mod = types.ModuleType("graph.checkpointer")
    checkpointer_mod.get_checkpointer = lambda: None
    sys.modules["graph.checkpointer"] = checkpointer_mod

if "service.prompt_builder" not in sys.modules:
    prompt_builder_mod = types.ModuleType("service.prompt_builder")
    prompt_builder_mod.build_system_prompt = lambda _base_dir: ""
    sys.modules["service.prompt_builder"] = prompt_builder_mod

if "graph.llm" not in sys.modules:
    llm_mod = types.ModuleType("graph.llm")
    llm_mod.build_llm_config_from_settings = lambda *_args, **_kwargs: {}
    llm_mod.get_llm = lambda *_args, **_kwargs: object()
    sys.modules["graph.llm"] = llm_mod

if "tools" not in sys.modules:
    tools_module = types.ModuleType("tools")
    tools_module.get_all_tools = lambda _base_dir: []
    sys.modules["tools"] = tools_module

if "service.memory_indexer" not in sys.modules:
    memory_indexer_mod = types.ModuleType("service.memory_indexer")
    memory_indexer_mod.memory_indexer = SimpleNamespace(retrieve=lambda *_args, **_kwargs: [])
    sys.modules["service.memory_indexer"] = memory_indexer_mod

if "service.session_manager" not in sys.modules:
    session_manager_mod = types.ModuleType("service.session_manager")
    session_manager_mod.SessionManager = type("SessionManager", (), {})
    sys.modules["service.session_manager"] = session_manager_mod

if "memory_module_v2.service.config" not in sys.modules:
    memory_config_mod = types.ModuleType("memory_module_v2.service.config")
    memory_config_mod.get_memory_backend = lambda: "none"
    memory_config_mod.get_memory_v2_inject_mode = lambda: "tool"
    sys.modules["memory_module_v2.service.config"] = memory_config_mod

if "memory_module_v2.integrations.middleware" not in sys.modules:
    memory_mw_mod = types.ModuleType("memory_module_v2.integrations.middleware")
    memory_mw_mod.build_memory_context = lambda _query: ""
    sys.modules["memory_module_v2.integrations.middleware"] = memory_mw_mod

from backend.graph.agent_factory import AgentConfig, create_agent_from_config


class _FakeLLM:
    """模拟 LLM，支持 bind_tools。"""
    def bind_tools(self, tools):
        return self

    def invoke(self, messages, **kwargs):
        return _FakeAIMessage("test response")


class _FakeAIMessage:
    def __init__(self, content):
        self.content = content
        self.tool_calls = []


def test_graph_creation_with_guardian_enabled(monkeypatch: pytest.MonkeyPatch) -> None:
    """Guardian 启用时，graph 包含 guardian 节点。"""
    config = AgentConfig(
        llm=_FakeLLM(),
        tools=[],
        system_prompt="",
        guardian_enabled=True,
        use_summarization=False,
    )
    compiled = create_agent_from_config(config)
    # 编译成功即可，graph 结构通过节点和边验证
    assert compiled is not None
    assert hasattr(compiled, "_graph")
    graph = compiled._graph
    assert "guardian" in graph._nodes
    assert "agent" in graph._nodes
    assert "tools" in graph._nodes
    assert "guardian" in graph._conditional_edges
    assert "agent" in graph._conditional_edges


def test_graph_creation_with_guardian_disabled(monkeypatch: pytest.MonkeyPatch) -> None:
    """Guardian 禁用时，guardian 节点仍然存在但不会阻断。"""
    config = AgentConfig(
        llm=_FakeLLM(),
        tools=[],
        system_prompt="",
        guardian_enabled=False,
        use_summarization=False,
    )
    compiled = create_agent_from_config(config)
    assert compiled is not None
    graph = compiled._graph
    assert "guardian" in graph._nodes
    assert "agent" in graph._nodes


def test_graph_has_correct_edges() -> None:
    """验证 graph 的边结构：guardian → agent → tools → agent 循环。"""
    config = AgentConfig(
        llm=_FakeLLM(),
        tools=[],
        system_prompt="",
        guardian_enabled=True,
        use_summarization=False,
    )
    compiled = create_agent_from_config(config)
    graph = compiled._graph

    # Guardian 条件边
    assert "guardian" in graph._conditional_edges
    cond_fn, mapping = graph._conditional_edges["guardian"]
    assert mapping.get("agent") == "agent"
    assert mapping.get("__end__") == "__end__"

    # Agent 条件边
    assert "agent" in graph._conditional_edges
    cond_fn, mapping = graph._conditional_edges["agent"]
    assert mapping.get("tools") == "tools"
    assert mapping.get("__end__") == "__end__"

    # Tools → Agent 边
    assert graph._edges.get("tools") == "agent"

    # 入口点
    assert graph._entry_point == "guardian"
