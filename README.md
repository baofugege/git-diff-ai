# git-diff-ai

`git-diff-ai` 是一个轻量级命令行工具，能够根据 `git diff` 的内容自动生成**规范的 commit message**、**PR 描述**或**代码审查摘要**。  
它通过调用 OpenAI 或任何兼容 API（如本地 Ollama、DeepSeek 等）来理解代码变更，帮助你节省构思提交信息的时间，并统一团队的提交风格。

## ✨ 功能

- 一键生成符合 [Conventional Commits](https://www.conventionalcommits.org/) 的提交信息
- 支持生成 PR / 审查摘要（Markdown 格式）
- 兼容 OpenAI 以及任意兼容 API（本地模型、第三方代理）
- 自定义提示词，注入 `{diff}` 占位符
- 流式输出，可随时停止
- 支持管道输入、文件输入、暂存区/工作区自动获取 diff

## 📦 安装

```bash
pip install git-diff-ai
```

（或从源码安装）

```bash
git clone https://github.com/yourname/git-diff-ai.git
cd git-diff-ai
pip install .
```

## 🚀 快速开始

1. **设置 API 密钥**

   ```bash
   export OPENAI_API_KEY="sk-xxxxxx"
   ```

   也可通过 `--api-key` 参数传入，或配置环境变量。

2. **暂存你的改动**

   ```bash
   git add -A
   ```

3. **运行工具**

   ```bash
   git diff-ai
   ```

   将自动获取暂存区差异并输出建议的 commit message。

4. **复制结果并提交**

   直接将输出复制为 commit message，或配合 `git commit -m "$(git diff-ai)"` 直接使用。

## 🧪 使用示例

```bash
# 生成 commit message（默认）
git diff-ai

# 生成 PR 描述
git diff-ai --type pr

# 生成代码审查摘要
git diff-ai --type review

# 从管道读取 diff
git diff HEAD~1 | git diff-ai --stdin

# 从文件读取 diff
git diff-ai --diff-file my.patch

# 使用自定义模型和 API 端点（如 Ollama）
git diff-ai --model llama3 --base-url http://localhost:11434/v1

# 自定义提示词
git diff-ai --prompt "根据以下变更写出3条备选 commit message：{diff}"
```

## ⚙️ 命令行参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--staged / --unstaged` | 使用暂存区 diff（默认 `--staged`）或工作区 diff | `--staged` |
| `--stdin` | 从标准输入读入 diff | 关闭 |
| `--diff-file PATH` | 从指定文件读入 diff | 无 |
| `--type` | 输出类型：`commit`, `pr`, `review` | `commit` |
| `--model` | 模型名称 | `gpt-4o-mini` |
| `--api-key` | API 密钥（也可用环境变量 `OPENAI_API_KEY`） | 环境变量 |
| `--base-url` | API 基地址 | `https://api.openai.com/v1` |
| `--temperature` | 生成温度 | `0.3` |
| `--max-tokens` | 最大生成 token 数 | `500` |
| `--prompt` | 自定义提示词，用 `{diff}` 占位差异内容 | 内置提示词 |
| `--no-stream` | 禁用流式输出，一次性返回结果 | 关闭 |
| `--help` | 显示帮助信息 | - |

## 🔧 本地模型配置

任何兼容 OpenAI Chat Completions 接口的服务都可以使用。例如：

- **Ollama**  
  `git diff-ai --base-url http://localhost:11434/v1 --model llama3`

- **LM Studio**  
  `git diff-ai --base-url http://localhost:1234/v1 --model your-model`

- **DeepSeek**  
  `git diff-ai --base-url https://api.deepseek.com/v1 --model deepseek-chat`

## 📄 许可

MIT