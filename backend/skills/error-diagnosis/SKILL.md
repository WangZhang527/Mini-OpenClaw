---
name: 错误诊断
description: 分析报错信息，定位原因并给出排查步骤。适用于用户遇到代码错误、命令失败场景。
---

## 触发条件

用户遇到以下情况时使用：
- 代码报错（任何语言）
- 命令执行失败
- 程序崩溃
- 运行时异常
- "报错了"、"出错了"、"失败了"

## 执行步骤

### Step 1: 解析错误信息

1. 提取错误类型（看第一行）
2. 提取文件/行号信息
3. 提取错误消息主体
4. 分析堆栈跟踪（如果有）

### Step 2: 匹配错误模式

根据错误类型，匹配常见原因：

| 错误类型 | 常见原因 | 首选用排查步骤 |
|---------|---------|----------------|
| SyntaxError | 缺少括号/引号/冒号/缩进错误 | 检查报错行附近的括号、引号、缩进 |
| IndentationError | 缩进不一致 | 用空格替换 tab，或统一缩进 |
| ImportError / ModuleNotFoundError | 模块未安装、路径错误 | `pip install` 或检查 PYTHONPATH |
| NameError | 变量未定义、拼写错误 | 检查变量名是否定义 |
| TypeError | 参数类型/个数不对 | 检查函数签名和调用参数 |
| AttributeError | 对象没有该属性 | 检查对象类型和可用属性 |
| KeyError | 字典 key 不存在 | 检查 key 名称 |
| IndexError | 列表/数组索引越界 | 检查索引范围 |
| FileNotFoundError | 文件路径错误 | 检查文件是否存在 |
| ConnectionError | 网络不可达 | 检查网络/服务状态 |
| PermissionError | 权限不足 | 检查文件权限或加 sudo |
| TimeoutError | 请求超时 | 增加超时时间或检查服务 |

### Step 3: 给出排查步骤

针对匹配的常见原因，给出：

1. **最可能的原因**（按概率排序）
2. **排查步骤**（从易到难）
3. **快速验证方法**

### Step 4: 给出解决方案

如果能确定原因，给出具体的解决方案代码或命令。

---

## 常见错误速查

### Python

```
# SyntaxError
- 缺少冒号(:) 在 if/for/def/class 后
- 缺少引号('' / "") 
- 括号不匹配

# ImportError
- pip install <module>
- 检查 sys.path

# TypeError
- 检查参数类型
- 检查参数个数

# FileNotFoundError
- os.path.exists() 检查
- 相对路径 vs 绝对路径
```

### JavaScript/Node

```
# SyntaxError
- 缺少分号/括号
- 模板字符串反引号

# ReferenceError
- 变量未声明
- 拼写错误

# TypeError
- 调用非函数
- undefined.xxx
```

### 命令行

```
# command not found
- 检查 PATH
- which <command>

# Permission denied
- chmod +x
- sudo

# No such file or directory
- 检查路径
- 相对 vs 绝对
```

---

## 输出格式

```markdown
## 错误分析

**错误类型**: <类型>
**错误消息**: <关键信息>
**位置**: <文件:行号>（如果有）

## 可能原因

1. <原因1> - 概率: 高/中/低
2. <原因2> - 概率: 中/低

## 排查步骤

1. <步骤1>
2. <步骤2>

## 建议方案

<具体方案>
```

---

## 禁止行为

- 不要在未分析错误的情况下给解决方案
- 不要猜测原因（明确说明"可能"）
- 不要忽略错误信息中的关键位置（文件/行号）