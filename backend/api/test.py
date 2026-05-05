"""
对接 AgentBench 的测试接口
运行: cd backend && uvicorn api.test:test_app --host 0.0.0.0 --port 8003
"""

import json
import os
import sys
from datetime import datetime
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

# 添加路径确保能导入
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 初始化配置和组件
from config import get_settings
from graph.checkpointer import init_checkpointer_async
from graph.agent import agent_manager
from tools.skills_scanner import refresh_snapshot


# 初始化函数
async def init_agent():
    """初始化 agent"""
    settings = get_settings()
    await init_checkpointer_async()
    refresh_snapshot(settings.backend_dir)
    agent_manager.initialize(settings.backend_dir)
    return agent_manager


# 预初始化
_agent_manager = None


async def get_agent():
    global _agent_manager
    if _agent_manager is None:
        _agent_manager = await init_agent()
    return _agent_manager


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: List[Message]
    model: str = "default"
    stream: bool = False


test_app = FastAPI(title="AgentBench Test API")


@test_app.on_event("startup")
async def startup():
    """启动时初始化"""
    await get_agent()


@test_app.post("/v1/chat/completions")
async def chat_completions(request: ChatRequest):
    """兼容 OpenAI 格式，供 AgentBench 调用"""

    # 提取最后一条 user 消息
    user_message = None
    for msg in reversed(request.messages):
        if msg.role == "user":
            user_message = msg.content
            break

    if not user_message:
        raise HTTPException(status_code=400, detail="No user message found")

    if request.stream:
        agent_mgr = await get_agent()

        async def event_generator():
            try:
                async for event in agent_mgr.astream(user_message, [], None):
                    if event.get("type") == "token":
                        content = event.get("content", "")
                        yield {"data": json.dumps({
                            "id": "chatcmpl-test",
                            "object": "chat.completion.chunk",
                            "created": int(datetime.now().timestamp()),
                            "model": request.model,
                            "choices": [{
                                "delta": {"content": content},
                                "index": 0,
                                "finish_reason": None
                            }]
                        })}
                yield {"event": "done", "data": "[DONE]"}
            except Exception as e:
                yield {"data": json.dumps({"error": str(e)})}

        return StreamingResponse(event_generator(), media_type="text/event-stream")

    # 非流式
    agent_mgr = await get_agent()
    full_content = ""
    try:
        async for event in agent_mgr.astream(user_message, [], None):
            if event.get("type") == "token":
                full_content += event.get("content", "")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {
        "id": f"chatcmpl-{int(datetime.now().timestamp())}",
        "object": "chat.completion",
        "created": int(datetime.now().timestamp()),
        "model": request.model,
        "choices": [{
            "message": {"role": "assistant", "content": full_content},
            "index": 0,
            "finish_reason": "stop"
        }]
    }


@test_app.get("/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(test_app, host="0.0.0.0", port=8003)