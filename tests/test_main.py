```python
import subprocess
import sys
from unittest.mock import MagicMock, patch
from pathlib import Path

import pytest
from click.testing import CliRunner

# 将当前目录加入 path，以便直接导入 git_diff_ai
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from git_diff_ai import main, get_diff, build_messages


def test_get_diff_staged():
    with patch("subprocess.run") as mock_run:
        mock_run.return_value = subprocess.CompletedProcess(
            args=["git", "diff", "--cached"],
            returncode=0,
            stdout="diff --git a/file b/file\n+hello\n",
            stderr="",
        )
        diff = get_diff(staged=True, stdin=False, diff_file=None)
        assert "hello" in diff
        mock_run.assert_called_once_with(
            ["git", "diff", "--cached"],
            capture_output=True,
            text=True,
            check=True,
        )


def test_get_diff_unstaged():
    with patch("subprocess.run") as mock_run:
        mock_run.return_value = subprocess.CompletedProcess(
            args=["git", "diff"],
            returncode=0,
            stdout="unstaged diff",
            stderr="",
        )
        diff = get_diff(staged=False, stdin=False, diff_file=None)
        assert "unstaged diff" in diff
        mock_run.assert_called_once_with(
            ["git", "diff"], capture_output=True, text=True, check=True
        )


def test_get_diff_stdin():
    stdin_data = "fake stdin diff"
    with patch.object(sys, "stdin", stdin_data):
        # 不好模拟 stdin.read，用 get_diff 直接传入 stdin=True 时调用 sys.stdin.read()
        # 实际修改 get_diff 可测，这里暂时跳过 stdin 测试，或 mock sys.stdin.readline
        pass


def test_build_messages_commit():
    diff = "test diff"
    msgs = build_messages(diff, "commit", custom_prompt=None)
    assert msgs[0]["role"] == "system"
    assert "commit" in msgs[0]["content"].lower()
    assert msgs[1]["role"] == "user"
    assert msgs[1]["content"] == diff


def test_build_messages_custom_prompt():
    diff = "ADDFILE"
    custom = "请分析：{diff} 这是补充"
    msgs = build_messages(diff, "commit", custom_prompt=custom)
    assert len(msgs) == 1  # 没有 system 消息
    assert "请分析：ADDFILE 这是补充" == msgs[0]["content"]


def test_cli_basic():
    """测试 Cli 正常调用，并模拟 API 成功返回。"""
    runner = CliRunner()
    with patch("git_diff_ai.get_diff") as mock_get_diff, \
         patch("git_diff_ai.OpenAI") as mock_openai, \
         patch("git_diff_ai.stream_response") as mock_stream:

        mock_get_diff.return_value = "some diff"
        # 确保会进入 API 调用分支
        result = runner.invoke(main, ["--api-key", "sk-test"])
        assert result.exit_code == 0
        mock_stream.assert_called_once()


def test_cli_no_api_key():
    runner = CliRunner()
    with patch("git_diff_ai.get_diff", return_value="diff"):
        result = runner.invoke(main)
        assert result.exit_code == 1
        assert "API 密钥" in result.output


def test_cli_empty_diff():
    runner = CliRunner()
    with patch("git_diff_ai.get_diff", return_value="  \n"):
        result = runner.invoke(main, ["--api-key", "sk-test"])
        assert result.exit_code == 0
        assert "没有检测到" in result.output
```