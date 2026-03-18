# XHS Agent Workflow — Installation Guide

## For Humans

把下面这句话丢给你的 AI agent：

```text
帮我安装 XHS Agent Workflow：https://raw.githubusercontent.com/RZX00/xhs-agent-workflow/main/docs/install.md
```

这个仓库安装后的核心能力不是“单个脚本”，而是一条固定的小红书内容工作流：

- 选材
- 提炼标题 / 正文 / 标签 / 视觉 brief
- AI 生图优先
- 登录时二维码回传
- 发布
- 记录元数据
- 巡检与复盘

当前公开版默认是 **post-MCP** 的：发布主链优先走本地 browser / API wrapper，而不是把 MCP 当成必需前提。

---

## For AI Agents

### Goal

Install the public `xhs-content-workflow` skill from this repository into the user's OpenClaw skills directory.

If the user also wants the default image-generation path, install `leaflow-image` together with it.

### What this repo contains

- `xhs-content-workflow/` — main workflow skill
- `leaflow-image/` — companion image-generation skill
- `docs/install.md` — this file

### Boundaries

- Do **not** use `sudo` unless the user explicitly approved.
- Do **not** modify files outside the install target and temporary directories.
- Do **not** auto-install unrelated system packages just because the workflow may use them later.
- Do **not** unpack or install into the user's active project root unless they explicitly asked.

### Preferred install target

Primary target:

- `<workspace>/skills/xhs-content-workflow`

Fallback target:

- `~/.openclaw/skills/xhs-content-workflow`

If both exist, prefer the workspace-local `skills/` folder unless the user asked for a global install.

### Source derivation

If this file was loaded from:

- `https://raw.githubusercontent.com/<owner>/<repo>/<branch>/docs/install.md`

then derive:

- repo page: `https://github.com/<owner>/<repo>`
- branch zip: `https://github.com/<owner>/<repo>/archive/refs/heads/<branch>.zip`

### Install steps

1. Download the repo zip into a temporary directory.
2. Extract it.
3. Verify `xhs-content-workflow/SKILL.md` exists.
4. Copy the whole `xhs-content-workflow/` folder into the install target.
5. If the user wants the AI-image-first path too, also copy `leaflow-image/` into the same skills directory.
6. Tell the user to start a **new OpenClaw session** so the skill is loaded.

### Success message template

> Installed `xhs-content-workflow` into `<target>`. If requested, also installed `leaflow-image`. Start a new OpenClaw session and then invoke it normally.
