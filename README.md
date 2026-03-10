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

- `xhs-content-workflow/` — 可安装的 skill 目录
- `docs/install.md` — 给 AI agent 的安装说明
- `PROMPT_TEMPLATE.txt` — 可直接复制的安装提示词
- `xhs-content-workflow.skill` — 打包后的技能文件

## 手动安装

把 `xhs-content-workflow/` 放到以下任一位置：

- `<workspace>/skills/xhs-content-workflow`
- `~/.openclaw/skills/xhs-content-workflow`

然后开启新的 OpenClaw session。

## License

本项目采用 **MIT License**。


## 配套技能

这个公开版仓库当前先发布主工作流技能：`xhs-content-workflow`。

配套能力建议后续搭配：

- `leaflow-image`：用于 OpenAI-compatible / chat-completions 风格的生图接口
- `xhs-bauhaus-poster`：用于纯黑包豪斯文字封面回退

第一版先把主工作流公开出去，后续再补 companion skill 的独立发布仓库或二级说明。

