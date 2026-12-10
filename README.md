# sci-diagram-pptx (`photo-images`)

**AI-Native 科研一次成图与学术/报奖 PPTX 生成知识库** —— 一套仓库同时兼容 **Gemini (Antigravity / Gemini CLI / Web)**、**Claude (Claude Code / Desktop / Web)**、**GPT (Codex / ChatGPT)** 与 **DeepSeek (Web / API / Cline / Cursor)**。

---

## 核心设计理念

传统图库只存成品截图，AI 模仿时容易文字重叠、箭头错位、风格漂移。本仓库将科研绘图与 PPTX 能力解耦为 **四位一体架构**：

1. **视觉规范层 (`styles/*.json`)**：固化 4 套经过实战验证的学术/工程配色与字号体系（国自然低饱和学术、高校报奖红蓝、工程算法蓝灰、分布式现代多层）。
2. **范式蓝图层 (`patterns/`)**：沉淀 12 个脱敏通用布局骨架（HTML+CSS+SVG 科研图骨架 + 5 类原生 16:9 汇报 PPT 母版）。
3. **积木与素材层 (`components/` + `assets/`)**：独立沉淀神经网络 MLP、门控循环单元 GRU、3D 坐标系变换等 SVG 微组件，以及去底 3D 硬件渲染图。
4. **多 AI 适配与渲染链 (`SKILL.md` + `adapters/` + `scripts/` + `mcp_server/`)**：
   - **本地 Agent / IDE 模式**：自动查索引 → 复用骨架 → 渲染 300DPI PNG/PDF 或编译原生可编辑 `.pptx` → 视觉自检闭环。
   - **纯网页对话模式**：通过 `adapters/system-prompt-web.md` 一键复制给 DeepSeek / ChatGPT / Gemini Web / Claude.ai，零环境直接输出自包含 HTML 科研图或 `python-pptx` 脚本。

---

## 多 AI 接入指南（Gemini / Claude / GPT / DeepSeek）

| AI 平台 / 工具 | 推荐接入方式 | 自动读取入口 |
| :--- | :--- | :--- |
| **Antigravity / Gemini CLI** | 直接打开本仓库或将本仓库链接到 skills 目录 | `SKILL.md` + `GEMINI.md` |
| **Claude Code** | 在本仓库目录启动 `claude`，或注册 MCP Server | `SKILL.md` + `CLAUDE.md` |
| **OpenAI Codex / GPT CLI** | 在本仓库目录运行 `codex` | `SKILL.md` + `AGENTS.md` |
| **Cursor / Windsurf** | 打开本仓库即自动加载规则 | `.cursor/rules/sci-diagram.mdc` |
| **DeepSeek / GPT / Claude / Gemini (Cline / Roo Code)** | 配置 MCP Server（见下方）或直接引用 `SKILL.md` | `mcp_server/server.py` |
| **DeepSeek Web / ChatGPT / Gemini Web / Claude.ai** | 复制 [`adapters/system-prompt-web.md`](adapters/system-prompt-web.md) 作为系统提示词 | 纯对话零依赖模式 |

### MCP Server 配置（零第三方 SDK 依赖）

适用于 Claude Desktop、Claude Code、Cursor、Gemini CLI、Antigravity、Cline（可挂载 DeepSeek / GPT API）：

```json
{
  "mcpServers": {
    "sci-diagram-pptx": {
      "command": "python",
      "args": ["/path/to/photo-images/mcp_server/server.py"]
    }
  }
}
```

---

## 快速开始（本地运行）

### 1. 安装轻量依赖
```bash
pip install -r requirements.txt
```
> 渲染科研图会自动调用本机自带的 Edge / Chrome / Chromium 无头模式（无需额外安装 Playwright）。

### 2. 渲染高清科研图（300DPI 级 PNG / 矢量 PDF）
```bash
python scripts/render_figure.py patterns/roadmap/nsfc-3tier-framework/blueprint.html --out examples/outputs/nsfc-3tier-framework.png --width 1600 --height 900 --scale 2
```

### 3. 一键生成原生可编辑 16:9 汇报 PPTX
```bash
python scripts/build_pptx.py examples/sample_deck.json --out examples/outputs/sample_report_deck.pptx
```

### 4. 沉淀新图入库（自动提取色板并刷新 AI 索引）
1. 将新参考图放入 `inbox/`（默认已被 `.gitignore` 忽略，避免误传未脱敏涉密原图）；
2. 运行入库脚手架：
```bash
python scripts/ingest.py --name my-new-arch --category architecture --title "我的新系统架构" --ref-image inbox/ref.png
```
3. 或运行 `python scripts/build_gallery.py` 刷新 `catalog/index.json` 与 [`catalog/GALLERY.md`](catalog/GALLERY.md)。

---

## 仓库目录结构

```text
photo-images/
├── SKILL.md                   # 跨平台 Open Agent Skill 核心规范
├── AGENTS.md                  # Codex / GPT / 通用 Agent 入口
├── CLAUDE.md                  # Claude Code 入口
├── GEMINI.md                  # Gemini CLI / Antigravity 入口
├── .cursor/rules/             # Cursor IDE 规则适配
├── adapters/                  # Web 对话版统一 System Prompt（DeepSeek/ChatGPT/Gemini/Claude）
├── catalog/
│   ├── index.json             # AI 低 Token 检索索引（自动生成）
│   ├── GALLERY.md             # 范式与配色图鉴总览（自动生成）
│   └── taxonomy.yaml          # 分类与拓扑词典
├── styles/                    # 4 套 Design Tokens（HEX 色板、字号、字体规范）
├── patterns/                  # 12 个黄金范式蓝图（roadmap / architecture / flowchart / slides）
├── components/                # 可复用科研 SVG 积木（MLP / GRU / 3D 坐标系）
├── assets/                    # 3D 硬件与场景视觉素材库
├── scripts/                   # 渲染器、PPTX 编译器、索引生成器、入库脚本
├── mcp_server/                # 零依赖 stdio JSON-RPC MCP Server
├── examples/                  # 端到端科研图与 5 页示范 PPTX
└── inbox/                     # 本地待处理原图区（默认 gitignore 保护隐私）
```

详细范式清单请查看 [`catalog/GALLERY.md`](catalog/GALLERY.md)。
