---
name: 代码探索
description: 快速了解目录结构、关键文件和模块依赖。适用于用户想快速了解某个项目/目录结构场景。
---

## 触发条件

用户表达以下意图时使用：
- "了解项目结构"
- "这个目录有什么"
- "快速看看"
- "这是什么项目"
- "帮我看一下"
- "探索"、"explore"
- "看看有哪些模块"

## 执行步骤

### Step 1: 确定目标目录

1. 用户指定目录 → 使用用户指定的目录
2. 用户未指定 → 默认当前目录

### Step 2: 识别项目类型

根据关键文件判断项目类型：

| 语言/框架 | 关键文件 |
|---------|---------|
| Node.js | package.json |
| Python | requirements.txt / pyproject.toml / setup.py |
| Go | go.mod |
| Rust | Cargo.toml |
| Java | pom.xml / build.gradle |
| C# | .csproj |
| PHP | composer.json |

### Step 3: 列出目录结构

使用 `ls -la` 或 `tree` 列出目录结构。

- 优先列出根目录
- 递归到第二层（不要一次性列出所有）
- 按文件类型分组

### Step 4: 识别关键文件

**入口文件**：
| 类型 | 文件 |
|------|------|
| Web | index.html, main.ts, app.js |
| CLI | main.py, main.go, main.rs |
| Server | server.js, app.py, main.go |

**配置文件**：
| 类型 | 文件 |
|------|------|
| Node | package.json, tsconfig.json |
| Python | .env.example, pyproject.toml |
| Docker | Dockerfile, docker-compose.yml |
| CI | .github/workflows/ |

### Step 5: 分析依赖关系（可选）

如果用户需要了解模块间关系：
- 查看 import/require 语句
- 查看入口文件的导入

---

## 输出格式

```markdown
## 项目概览

**目录**: <path>
**项目类型**: <Node.js / Python / ...>

## 目录结构

```
<目录树>
```

## 关键文件

| 文件 | 用途 |
|------|------|
| 文件1 | 用途1 |
| 文件2 | 用途2 |

## 入口文件

- <入口文件>: <说明>
```

---

## 注意事项

- 不要一次性展示整个目录树（会很乱）
- 优先展示用户可能关心的文件
- 先了解用户想了解什么，再深入
- 目录特别大时，询问用户想看哪部分