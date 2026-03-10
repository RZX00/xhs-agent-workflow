# XHS Agent Workflow — Installation Guide

## For Humans

Copy this to your AI agent:

```text
帮我安装 XHS Agent Workflow：https://raw.githubusercontent.com/RZX00/xhs-agent-workflow/main/docs/install.md
```

---

## For AI Agents

### Goal

Install the `xhs-content-workflow` skill from the same GitHub repo as this `install.md` file into the user's OpenClaw skills directory.

This repository contains:

- `xhs-content-workflow/` — the main workflow skill folder
- `leaflow-image/` — the companion image-generation skill folder
- `docs/install.md` — this installation guide

### Boundaries

- Do **not** use `sudo` unless the user explicitly approved.
- Do **not** modify files outside the skill install target and temporary directories.
- Do **not** auto-install extra system packages just because the skill may use them later.
- Do **not** unpack or install into the user's active project root unless they explicitly asked.

### Install target

Preferred target:

- `<workspace>/skills/xhs-content-workflow`

Fallback target:

- `~/.openclaw/skills/xhs-content-workflow`

If both exist, prefer the workspace-local `skills/` folder unless the user asks for a global install.

### Source derivation

If this file was loaded from:

- `https://raw.githubusercontent.com/<owner>/<repo>/<branch>/docs/install.md`

then derive:

- repo page: `https://github.com/<owner>/<repo>`
- branch zip: `https://github.com/<owner>/<repo>/archive/refs/heads/<branch>.zip`

### Install steps

1. Download the repo zip to a temporary directory.
2. Extract it.
3. Verify `xhs-content-workflow/SKILL.md` exists.
4. Copy the whole `xhs-content-workflow/` folder into the install target.
5. If the user wants the image provider companion skill too, also copy `leaflow-image/` into the same skills directory.
6. Tell the user to start a **new OpenClaw session** so the skill is loaded.

### Success message template

> Installed `xhs-content-workflow` into `<target>`. Start a new OpenClaw session and then invoke it normally.
