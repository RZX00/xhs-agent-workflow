> **已停止维护（2026-10）**：本仓库不再更新。发布环节依赖未随仓库提供的 `xhs_cli`，小红书创作者页面改版后可能已无法使用；自动发布还有账号受限的风险。

# 🚀 XHS Agent Workflow

<p align="center">
  <img src="./docs/assets/banner.png" alt="XHS Agent Workflow banner" width="100%" />
</p>

## 一句话安装

```text
帮我安装 XHS Agent Workflow：https://raw.githubusercontent.com/RZX00/xhs-agent-workflow/main/docs/install.md
```

> 这不是一个“单独发帖脚本”。
>
> 这是一个面向 **小红书内容自动化** 的公开工作流：从本地笔记/知识库里选材，提炼成标题与正文，优先走 AI 生图，必要时回退封面方案，遇到登录则把二维码发给你扫码，然后继续发布、记录、巡检和复盘。
>
> **当前公开版已经切到 post-MCP 架构：发帖主链不再依赖 MCP，而是使用本地 browser / API hybrid wrapper。**

---

## 它到底能干嘛

`xhs-content-workflow` 试图公开化一条真实可用的内容流水线，而不是只公开一个“生图脚本”或者“发帖按钮”。

它的目标是把下面这些环节串起来：

- 从**可配置内容源**里挑选素材（本地 Markdown、Obsidian、知识库导出等）
- 清掉私人碎片和噪音，提炼出可发布的**标题 / 正文 / 标签 / 视觉 brief**
- 默认走 **AI 生图优先**
- 如果 AI 图不够好，再回退到**文字海报 / 封面方案**
- 发布阶段默认走 **post-MCP 的本地 browser / API 混合路径**
- 如果浏览器发布器要求重新登录，不是在终端里卡死，而是**抓二维码并回传给你**
- 默认优先支持 **Feishu 回传登录二维码**
- 登录完成后继续发布
- 发布后记录元数据，方便后续**巡检、复盘、调策略**

一句话说透：

**它做的是“小红书内容工作流编排”，不是单点工具。**

---

## 这次公开版更新了什么

这次同步的核心不是改文案，而是**执行架构升级**：

- **移除 MCP 作为发帖主链依赖**
- 引入 **`publish_post.py` 稳定包装层**
- 默认采用 **browser / API hybrid routing**
- 当 tags / topics 需要确定性附着时，优先走 **API path**
- 当只是普通图文发布时，优先走 **creator-page browser path**
- browser path 失败时，在可行条件下可回退到 **API path**
- 登录二维码回传保留为硬要求，而不是终端里报一句错就算完

所以这次不是“小修小补”，而是把公开版从旧的 MCP 时代思路，推进到和内部版同一代的 **post-MCP workflow skeleton**。

---

## 适合谁

这个仓库适合：

- 想把本地笔记稳定变成小红书内容的人
- 想让 OpenClaw / AgentSkill 帮你跑固定内容流程的人
- 已经有自己的素材库、图像模型、发布器，但缺一个统一 workflow layer 的人
- 想把私有工作流脱敏后，整理成可复用公开版的人

如果你只想找一个“输入 prompt → 出图”的工具，这仓库不是重点。
如果你想找一条 **从内容源一路走到发布与复盘** 的固定 pipeline，这仓库就是干这个的。

---

## 固定工作流

```mermaid
flowchart LR
    A[内容源 / Notes / Markdown / Obsidian] --> B[清洗与提炼]
    B --> C[标题 / 正文 / 标签 / 视觉 Brief]
    C --> D[AI 生图优先]
    D --> E{图够好吗?}
    E -- 是 --> F[进入发布]
    E -- 否 --> G[回退文字海报 / 封面方案]
    G --> F
    F --> H{需要确定性 topics / 登录 / 发布路由?}
    H -- tags/topics --> I[优先 API path]
    H -- 普通图文 --> J[优先 browser path]
    J --> K{需要登录?}
    K -- 是 --> L[抓取登录二维码]
    L --> M[回传到 Feishu]
    M --> N[用户扫码]
    N --> O[继续发布]
    K -- 否 --> O
    I --> O
    O --> P[记录元数据]
    P --> Q[巡检]
    Q --> R[复盘 / 次日优化]
```

这条流程里，**“登录时自动把二维码发给人扫码”是硬要求，不是可有可无的小细节。**

很多所谓自动化一到登录就废了，只会在终端里吐一句报错。
这个工作流要求的是：**登录也要被编排进流程里。**

---

## 这个公开版和“私有脚本堆”有什么区别

公开版刻意做了几件事：

- 不写死某个人的绝对路径
- 不内置某个人的 API key / 账号 / callback id
- 不把某一种发布器写死成唯一方案
- 不把某一个图像模型提供商耦死在 workflow 层
- 不再把 MCP 当成默认主链依赖
- 把“二维码回传”从临时补丁抬升为**正式能力**

也就是说，这个仓库公开的不是你的隐私环境，而是**可迁移的流程骨架**。

---

## 仓库里有什么

### 1) `xhs-content-workflow/`

主工作流 skill。

职责：

- 定义固定阶段
- 约束输入输出
- 保持 workflow layer 稳定
- 给不同内容源、图像提供商、发布器、回调通道留适配空间

### 2) `leaflow-image/`

配套生图 skill（已去敏）。

职责：

- 面向 **OpenAI-compatible / chat-completions 风格** 图像接口
- 适合那些不能直接用 Gemini 原生 `generateContent`，但能通过 `/v1/chat/completions` 出图的供应商
- 可作为这个工作流里的默认 AI 配图路径之一

### 3) 默认公开脚本

当前公开版默认包含：

- `scripts/load_config.py` — 读取工作流配置
- `scripts/send_login_qr.py` — 回传登录二维码
- `scripts/publish_post.py` — post-MCP 稳定发布包装层
- `scripts/publish_via_camoufox.py` — creator-page browser adapter

### 4) `.skill` 打包文件

仓库已包含可分发产物：

- `xhs-content-workflow.skill`
- `leaflow-image.skill`

这意味着它不只是“文档样板”，而是已经整理成可以被 agent 安装/分发的 release 形态。

### 5) 安装与提示词文件

- `docs/install.md` — 给 agent 的安装说明
- `PROMPT_TEMPLATE.txt` — 一句话安装提示词模板

---

## 一个典型使用场景

比如你手上有一批 Obsidian 笔记。

你希望 agent 每次做的不是瞎猜，而是：

1. 从内容库里挑一个可发的主题
2. 把碎碎念整理成适合发小红书的表达
3. 生成标题、正文、标签和视觉 brief
4. 优先走 AI 生图
5. 如果账号掉登录，自动把二维码发到飞书
6. 你扫一下码
7. agent 按发布条件选择 browser / API 路径继续发布
8. 把这次发布记录下来，后面再巡检和复盘

这就是这套 workflow 想稳定交付的东西。

---

## 当前包含的公开能力

| 组件 | 作用 | 当前状态 |
| --- | --- | --- |
| `xhs-content-workflow` | 主工作流编排 | 已公开 |
| `leaflow-image` | 配套 AI 生图能力 | 已公开 |
| Post-MCP publish wrapper | 本地 browser / API 混合发布主链 | 已纳入默认实现 |
| Feishu QR callback | 登录二维码回传路径 | 已纳入固定流程 |
| 文字海报 fallback | 弱图时回退封面方案 | 工作流已预留 |
| 发布后巡检 / 复盘 | 元数据记录后的下游阶段 | 工作流已定义 |

---

## 这仓库**不会**替你做的事

为了保持公开版干净，这里**不会**包含：

- 你的私有 API key
- 你的飞书 open_id / chat_id
- 你的本地绝对路径
- 你的账号 Cookie / 登录态
- 某个私有发布器的私有环境细节

换句话说：
**这里公开的是“方法”和“流程”，不是你的隐私。**

---

## 当前限制

公开说清楚比较体面：

- 真实发布效果仍取决于你接的发布 adapter
- API path 是否可用，取决于你本地是否具备对应 `xhs_cli` / API 运行环境
- browser path 是否可用，取决于当前 creator-page DOM 和登录态
- 阅读量 / 曝光量这类字段，能不能直接拿到，要看你接入的平台能力
- Feishu 是当前优先支持的二维码回传通道；其他通道要额外接 adapter
- AI 生图默认优先，但图像质量仍取决于你自己的 provider / model 配置

这仓库解决的是 **workflow coordination**，不是替所有平台限制变魔术。

---

## 手动安装

把 `xhs-content-workflow/` 放到以下任一位置：

- `<workspace>/skills/xhs-content-workflow`
- `~/.openclaw/skills/xhs-content-workflow`

如果你也想要默认的 AI 生图能力，再把 `leaflow-image/` 一并放进去。

安装后开启一个**新的 OpenClaw session**，让 skill 被加载。

---

## Sponsor

`Leaflow` 被列为这个公开工作流里的图像生成赞助 / 支持方之一。

这表示：

- 仓库内包含面向其兼容接口的 `leaflow-image` 技能
- 但使用者仍需自行配置自己的 `base URL`、`model id` 与 `API key`
- 仓库不会内置任何私密凭据

---

## License

本项目采用 **MIT License**。
