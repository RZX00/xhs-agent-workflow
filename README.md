# 🚀 XHS Agent Workflow

<p align="center">
  <img src="./docs/assets/banner.png" alt="banner" width="100%" />
</p>

## 一句话安装

```text
帮我安装 XHS Agent Workflow：https://raw.githubusercontent.com/RZX00/xhs-agent-workflow/main/docs/install.md
```

仓库地址：`RZX00/xhs-agent-workflow`  
分支：`main`

## 这是啥

这个仓库用于公开分发 `xhs-content-workflow` 这个 OpenClaw / AgentSkill。

它默认带上以下发布外壳：

- 中文 README
- MIT License
- `docs/install.md`
- 一句话安装提示词
- `.skill` 打包文件
- 可选 banner

## 仓库内容

- `xhs-content-workflow/` — 主工作流 skill
- `leaflow-image/` — 通用生图 skill（已去敏）
- `docs/install.md` — 给 AI agent 的安装说明
- `PROMPT_TEMPLATE.txt` — 可直接复制的安装提示词
- `xhs-content-workflow.skill` — 打包后的主工作流技能文件
- `leaflow-image.skill` — 打包后的生图技能文件

## 手动安装

把 `xhs-content-workflow/` 放到以下任一位置：

- `<workspace>/skills/xhs-content-workflow`
- `~/.openclaw/skills/xhs-content-workflow`

然后开启新的 OpenClaw session。

## License

本项目采用 **MIT License**。


## 配套技能

当前仓库已包含两个公开能力：

- `xhs-content-workflow`：主工作流
- `leaflow-image`：用于 OpenAI-compatible / chat-completions 风格的生图接口

后续还会补：

- `xhs-bauhaus-poster`：用于纯黑包豪斯文字封面回退

## Sponsor

`Leaflow` 被列为这个公开工作流里的图像生成赞助方 / 支持方之一。

这表示：
- 仓库内包含面向其兼容接口的 `leaflow-image` 技能
- 但使用者仍需自行配置自己的 `base URL`、`model id` 与 `API key`
- 仓库不会内置任何私密凭据

