```python
#!/usr/bin/env python3
"""
git-diff-ai - 用 AI 自动生成 commit message / PR 描述 / 代码审查摘要。

用法:
    git diff-ai [选项]
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import click
from openai import OpenAI

# 内置提示词模板
PROMPTS = {
    "commit": (
        "你是一个资深软件工程师。请根据以下代码差异生成一条简洁、规范、"
        "符合 Conventional Commits 格式的提交信息（例如 'feat: add login page'）。"
        "只输出提交信息本身，不要额外解释，不要使用 markdown 代码块包裹。"
    ),
    "pr": (
        "你是一个开源项目维护者。请根据以下代码差异生成一份 Pull Request 描述，"
        "采用 Markdown 格式，包括变更摘要（Summary）、详细变更列表、"
        "可能影响以及测试说明。尽可能清晰、结构化。"
    ),
    "review": (
        "你是一个资深代码审查者。请对以下代码差异进行简洁的代码审查，"
        "指出潜在问题、安全风险、性能改进和最佳实践建议。使用 Markdown 格式。"
    ),
}


def get_diff(staged: bool, stdin: bool, diff_file: str | None) -> str:
    """获取 git diff 内容。"""
    if stdin:
        return sys.stdin.read()
    if diff_file:
        return Path(diff_file).read_text(encoding="utf-8")
    cmd = ["git", "diff", "--cached"] if staged else ["git", "diff"]
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, check=True
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        click.echo(f"❌ 无法执行 git diff: {e.stderr}", err=True)
        sys.exit(1)


def build_messages(
    diff: str,
    message_type: str,
    custom_prompt: str | None,
) -> list[dict[str, str]]:
    """构建发送给 API 的消息列表。"""
    if custom_prompt:
        user_content = custom_prompt.replace("{diff}", diff)
        # 如果没有占位符，则在末尾追加 diff
        if "{diff}" not in custom_prompt:
            user_content += f"\n\n{diff}"
        system_content = ""
    else:
        system_content = PROMPTS.get(message_type, PROMPTS["commit"])
        user_content = diff

    messages: list[dict[str, str]] = []
    if system_content:
        messages.append({"role": "system", "content": system_content})
    messages.append({"role": "user", "content": user_content})
    return messages


def stream_response(
    client: OpenAI,
    model: str,
    messages: list[dict[str, str]],
    temperature: float,
    max_tokens: int,
    no_stream: bool,
) -> None:
    """调用 API 并输出响应。"""
    kwargs = dict(
        model=model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=not no_stream,
    )
    if no_stream:
        resp = client.chat.completions.create(**kwargs)
        content = resp.choices[0].message.content
        click.echo(content)
    else:
        stream = client.chat.completions.create(**kwargs)
        for chunk in stream:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            if delta.content:
                click.echo(delta.content, nl=False)
        click.echo()  # 结尾换行


@click.command()
@click.option(
    "--staged/--unstaged",
    default=True,
    help="使用暂存区 diff（默认）或工作区 diff。",
)
@click.option(
    "--stdin",
    is_flag=True,
    help="从标准输入读取 diff（管道模式）。",
)
@click.option(
    "--diff-file",
    type=click.Path(exists=True),
    default=None,
    help="从指定文件读取 diff。",
)
@click.option(
    "--type",
    "message_type",
    type=click.Choice(["commit", "pr", "review"], case_sensitive=False),
    default="commit",
    help="生成的消息类型。（默认: commit）",
)
@click.option(
    "--model",
    default="gpt-4o-mini",
    help="模型名称。（默认: gpt-4o-mini）",
    show_default=True,
)
@click.option(
    "--api-key",
    envvar="OPENAI_API_KEY",
    default=None,
    help="API 密钥，可通过环境变量 OPENAI_API_KEY 设置。",
)
@click.option(
    "--base-url",
    default="https://api.openai.com/v1",
    help="API 基地址，用于本地/第三方模型。",
    show_default=True,
)
@click.option(
    "--temperature",
    type=float,
    default=0.3,
    help="生成温度。",
    show_default=True,
)
@click.option(
    "--max-tokens",
    type=int,
    default=500,
    help="最大输出长度。",
    show_default=True,
)
@click.option(
    "--prompt",
    default=None,
    help='自定义提示词，用 {diff} 占位代码差异。例: --prompt "分析以下变更: {diff}"',
)
@click.option(
    "--no-stream",
    is_flag=True,
    help="禁用流式输出。",
)
@click.version_option(version="0.1.0")
def main(
    staged: bool,
    stdin: bool,
    diff_file: str | None,
    message_type: str,
    model: str,
    api_key: str | None,
    base_url: str,
    temperature: float,
    max_tokens: int,
    prompt: str | None,
    no_stream: bool,
) -> None:
    """git-diff-ai —— 根据代码差异自动生成 commit message / PR 描述 / 代码审查摘要。"""
    # 获取 diff
    diff = get_diff(staged=staged, stdin=stdin, diff_file=diff_file)

    if not diff.strip():
        click.echo("⚠️  没有检测到代码变更。")
        sys.exit(0)

    # 检查 API 密钥
    if not api_key:
        click.echo("❌ 未设置 API 密钥。请通过 --api-key 参数或 OPENAI_API_KEY 环境变量提供。", err=True)
        sys.exit(1)

    # 初始化客户端
    client = OpenAI(api_key=api_key, base_url=base_url)

    # 构建消息
    messages = build_messages(diff=diff, message_type=message_type, custom_prompt=prompt)

    # 调用并输出
    try:
        stream_response(
            client=client,
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            no_stream=no_stream,
        )
    except Exception as e:
        click.echo(f"❌ API 调用失败: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
```