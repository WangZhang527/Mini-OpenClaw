---
name: Git 助手
description: 帮助完成 git 工作流：查看改动、生成 commit message、执行提交。适用于需要提交代码、查看变更场景。
---

## 触发条件

用户表达以下意图时使用：
- "提交"、"commit"、"git commit"
- "看看改了啥"、"git diff"
- "帮我提交"
- 任何 git 相关操作请求

## 执行步骤

### Step 1: 查看改动

1. 先执行 `git status` 确认状态
2. 执行 `git diff --stat` 看改动范围（文件数、行数）
3. 执行 `git diff` 看具体改动内容

### Step 2: 分析并生成 commit message

分析改动内容，按以下规则生成符合规范的 commit message：

**Commit Message 规范**：
```
<type>(<scope>): <subject>

<body>

<footer>
```

**Type 选择**：
- `feat`: 新功能
- `fix`: 修复 bug
- `docs`: 文档
- `style`: 格式（不影响代码）
- `refactor`: 重构
- `test`: 测试
- `chore`: 构建/工具

**生成规则**：
- 不超过 50 个字符
- 用中文，先说明"做什么"再说"为什么"
- 不要带句号

### Step 3: 用户确认

生成的 commit message 必须先展示给用户，待用户确认"可以"、"OK"、"确认"后再执行提交。

### Step 4: 执行提交

```bash
git add -A  # 或指定具体文件
git commit -m "<确认的 message>"
```

### Step 5: 可选 push

如果用户明确要求 push，执行 `git push`。

---

## 危险操作拦截（必须严格遵守）

以下操作**严格拦截**，需要用户**显式确认两次**才能执行：

| 操作 | 拦截理由 | 替代方案 |
|------|---------|---------|
| `git reset --hard` | **可能丢失未提交的改动** | 用 `git checkout .` 或 `git restore .` |
| `git clean -f` | **删除未跟踪文件不可恢复** | 手动删除或先 `git clean -n` 预览 |
| `git branch -D` | **强制删除可能丢失分支** | 用 `-d` 检查是否已合并 |
| `git push --force` | **可能覆盖他人提交** | 用 `--force-with-lease` 更安全 |

### 拦截执行流程

1. 检测到危险操作 → 提示用户"这是危险操作，需要确认"
2. 用户第一次确认 → 再次提示风险，要求二次确认
3. 两次确认后 → 询问是否仍然要执行，如果是再执行

---

## 禁止行为

- 不要自动执行任何可能丢失数据的操作
- 不要在用户确认前执行 commit
- 不要执行未经同意的 push
- 不要删除任何文件（除非用户明确要求）