# Mini-OpenClaw

针对智能编程辅助原型设计与开发的课题，构建一个具备记忆、技能系统的多智能体 AI 编程助手。

## 效果展示

### 页面
![](./UI.png)

### 使用展示
![](./in-use.png)

## 适合谁

拿来学习和扩展 Agent 功能的你

## 项目简介

### 主要工作

#### 1. 分层记忆系统

设计「短期滑动窗口 + 长期沉淀蒸馏」双层架构。

#### 2. 长期记忆

- 构建基于 LLM 的知识沉淀系统（包含用户偏好等），实现自动提取、合并与去重；
- 利用 LLM 将对话历史蒸馏入库，并基于 PostgreSQL 实现证据检索；
- 采用向量相似度 + BM25 混合检索，完成语义与关键词双路召回及融合排序。

#### 3. 能力编排层

采用渐进式披露机制，定义 Skill 规范，通过扫描自动生成索引快照；配置 Tools 注册，支持 Agent 自主解析 SKILL.md 执行，同时 Skill 能按需编排多个 Tools，并实现插件化扩展能力。

#### 4. Agent 核心工作流与系统实现

基于 LangGraph 构建多节点智能体，实现 Guardian 安全检查与 ReAct 推理链；对话结束可通过异步任务触发长期记忆提取，不阻塞主流程响应；最后通过采用前后端分离，基于 FastAPI + SSE 实现对话系统，配合三层架构与配置化管理，提升系统可维护性。

## 技术栈

### 后端

- Python 3.10+
- FastAPI + SSE
- LangChain + LangGraph
- OpenAI 兼容的多厂商 Chat / Embedding API
- Pgvector

### 前端

- Next.js 14 App Router
- React 18、TypeScript
- Tailwind CSS、Monaco Editor

### 前端端口

- 默认 `7788`

### 默认模型配置（可在 `backend/config/.env` 覆盖）

- LLM：`zhipu` / `glm-5`
- Embedding：`bailian` / `text-embedding-v4`

已支持的对话模型接入方式：**智谱 `zhipu`、百炼 `bailian`、DeepSeek `deepseek`、OpenAI 兼容 `openai`**（embedding 侧常见为 **百炼 / OpenAI 兼容**）。

## 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+、npm
- PostgreSQL + pgvector（用于记忆存储与检索）

### 启动后端

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

配置环境变量：**复制 `backend/config/.env.example` 为 `backend/config/.env`**，按文件内注释补齐密钥与模型。

启动 API：

```bash
uvicorn app:app --host 0.0.0.0 --port 8002 --reload
```

前端访问后端 `8002` 端口。

### 启动前端

```bash
cd frontend
npm install
npm run dev
```

浏览器打开 [http://localhost:3000](http://localhost:3000)。

## 5 分钟体验路线

1. 发一条普通消息，感受流式输出。
2. 打开右侧 Inspector，查看会话与关联文件。
3. 新建或编辑一个 skill，观察下一轮是否按 `SKILL.md` 行为变化。
4. 设置 `MEMORY_BACKEND=v2`，再问依赖历史语境的问题；可选切换 `MEMORY_V2_INJECT` 感受工具注入与强注入差异。
5. 在 `backend/sessions/*.json` 与 `memory_module_v2` 相关存储中对照蒸馏结果与检索命中，确认数据真实落盘、可追溯。

## 记忆系统

基于 LLM 的知识沉淀系统，目标不是「把所有内容塞进向量库」，而是 **索引层（可检索的结构化对象）** + **证据层（原始对话片段）**。

### 检索链路

- **dense**：Postgres `pgvector` 检索蒸馏对象
- **keyword**：BM25 检索 verbatim 证据
- **fusion**：RRF 或加权合并

因此 Agent 侧更易展示 **可回跳的原文依据**；记忆可治理、可增量重建。

### 记忆开关

| 变量 | 说明 |
|------|------|
| `MEMORY_BACKEND` | 设为 `v2` 启用 |
| `MEMORY_V2_INJECT` | `tool`（Agent 自主检索）/ `always`（每轮自动注入）/ `off` |
| `MEMORY_V2_INJECT_TOP_K` | 检索返回数量，默认 3 |

### 能力摘要

- 结构化蒸馏（session → exchange → 对象）
- 证据回跳（`session_id`、轮次范围）
- `pgvector` + BM25 + 融合排序
- 幂等入库、重建与阈值控制
- 命中来源、分数与回跳信息便于调试

### 可选：独立蒸馏模型

与主对话模型一致或更小更快（节省 token）：

```env
# DISTILL_PROVIDER=...
# DISTILL_MODEL=...
# DISTILL_API_KEY=...
# DISTILL_BASE_URL=...
```

## 系统能力

### Guardians（前置安全）

在 `backend/config/.env` 中常用项：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `GUARDIAN_ENABLED` | 启用 Guardian | `true` |
| `GUARDIAN_PROVIDER` | 模型提供商 | `openai` |
| `GUARDIAN_MODEL` | 模型名称 | `gpt-4.1-mini` |
| `GUARDIAN_TIMEOUT_MS` | 超时时间 | `1500` |
| `GUARDIAN_FAIL_MODE` | 失败模式 | `closed` |
| `GUARDIAN_BLOCK_MESSAGE` | 拦截文案 | 自定义 |

`closed`：Guardian 调用失败时拦截；`open`：失败时放行。

### 可选：对话摘要与 Checkpointer

| 变量 | 说明 |
|------|------|
| `SUMMARIZATION_ENABLED` | 启用对话摘要 |
| `SUMMARIZATION_TRIGGER_MESSAGES` | 触发消息条数 |
| `SUMMARIZATION_KEEP_MESSAGES` | 保留消息条数 |
| `CHECKPOINTER` | 启用 Postgres checkpointer |
| `POSTGRES_DSN` | Postgres 连接串 |

## 项目结构

```text
miniOpenClaw/
├── backend/
│   ├── api/                  # 聊天、会话、文件、压缩、配置、token 等
│   ├── config/               # 配置加载、运行时 config.json、.env
│   ├── graph/                # Agent 工厂、LLM、Guardian、Checkpointer
│   ├── tools/              # terminal / python_repl / fetch_url / read_file 等
│   ├── workspace/           # SOUL / IDENTITY / USER / AGENTS 等系统提示组件
│   ├── skills/              # 技能目录，核心为 SKILL.md
│   ├── memory_module_v2/    # 蒸馏、Postgres、pgvector、BM25、融合检索
│   ├── storage/            # 缓存与索引数据
│   └── app.py              # FastAPI 入口
└── frontend/
    └── src/
        ├── app/
        ├── components/
        └── lib/
```

## 核心概念

### 1. 文件即记忆

- 会话事实源：`sessions/*.json`
- `memory_module_v2`：把会话蒸馏为可检索对象，并保留指向原文的证据
- 向量与 BM25 索引为 **可重建缓存** — 删了也能从源文件拉回

### 2. 技能即插件

技能是目录中的 `SKILL.md`（例如 `backend/skills/git-helper/SKILL.md`）。Agent 先读 `SKILLS_SNAPSHOT.md` 再按需深入具体技能文件，便于审查与迭代。

### 3. Prompt 可解释

系统提示每次请求拼装，典型来源包括：

- `SKILLS_SNAPSHOT.md`
- `workspace/SOUL.md`、`IDENTITY.md`、`USER.md`、`AGENTS.md`
- 记忆检索结果

修改这些文件后，**下一轮请求即可生效**（无需改 Python 业务代码）。

## TODO LIST

- 学习 Claude Code，尝试融合会话压缩、subagent 分配、System Prompt 优化等机制
- 加入定时任务、心跳检测等功能

## 致谢

- memory_module_v2 思路论文来源 [https://arxiv.org/abs/2603.13017](https://arxiv.org/abs/2603.13017)
- 初版项目思路参考 [lyxhnu/langchain-miniopenclaw](https://github.com/lyxhnu/langchain-miniopenclaw)