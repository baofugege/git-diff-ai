```toml
[project]
name = "git-diff-ai"
version = "0.1.0"
description = "AI 驱动的 git diff 摘要工具，自动生成 commit message / PR 描述 / 代码审查建议"
readme = "README.md"
license = {text = "MIT"}
requires-python = ">=3.8"
dependencies = [
    "click>=8.0",
    "openai>=1.0.0",
]
classifiers = [
    "Environment :: Console",
    "Intended Audience :: Developers",
    "License :: OSI Approved :: MIT License",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.8",
    "Programming Language :: Python :: 3.9",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
]

[project.scripts]
git-diff-ai = "git_diff_ai:main"

[build-system]
requires = ["setuptools"]
build-backend = "setuptools.build_meta"
```