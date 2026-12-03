# dooring-skill

[h5-Dooring](https://github.com/MrXujiang/h5-Dooring) 的 Agent Skill：页面 DSL、
组件契约，以及三个拒绝让模型编造字段的脚本。

这是一个**领域型** Agent Skill 的参考实现——编码的不是通用流程，而是某个具体
代码库的不变量。面向使用 Claude Code / Codex / Cursor 等支持 `SKILL.md` 的
编码 Agent、需要在 h5-Dooring 里新增组件或生成页面的开发者。

## 快速开始

### 方式一：让 AI 助手自己装（推荐给小白）

在 Claude Code、Codex、Cursor、Cline、Copilot、Gemini CLI 或 DSH 里打开你的项目，
把下面这段**整段复制**发给它：

> 请把 https://github.com/lrcloveymf-afk/dooring-skill 里的 `dooring-dev` 技能
> 安装到当前项目，并证明它可用。步骤：
> 1. `git clone --depth 1 https://github.com/lrcloveymf-afk/dooring-skill`
>    （Windows 克隆到 `%TEMP%\dooring-skill`）。
> 2. 进入克隆下来的仓库，执行
>    `python scripts/install_skill.py --agent all --project <当前项目根目录>`。
>    不确定自己属于哪个 Agent 就用 `--agent all`，它只会补写本项目缺失的规则文件。
> 3. 跑自检并原样贴出结果：
>    `python skills/dooring-dev/scripts/validate_dsl.py --input skills/dooring-dev/assets/examples/01-text.json`
>    正常输出以 `{"ok": true` 开头。
> 4. 告诉我装到了哪些路径、自检是否通过。

装好后直接用大白话提需求：

- “生成一个 h5-Dooring 报名页，包含标题、轮播和表单。”
- “在 `src/materials/base/` 下加一个优惠券卡片组件。”

### 方式二：手动三条命令

```bash
git clone --depth 1 https://github.com/lrcloveymf-afk/dooring-skill /tmp/dooring-skill
cd /tmp/dooring-skill
python scripts/install_skill.py --agent all --project /你的/h5-Dooring/目录
```

离线自检：

```bash
python skills/dooring-dev/scripts/validate_dsl.py \
  --input skills/dooring-dev/assets/examples/01-text.json
# {"ok": true, "errors": [], "warnings": []}
```

| 你用的 Agent | 它读的位置 | 单独安装 |
| --- | --- | --- |
| DeepSeek Harness | `.agents/skills/` | `--agent dsh` |
| Claude Code | `.claude/skills/` | `--agent claude-code` |
| Codex | `AGENTS.md` | `--agent codex` |
| Cursor | `.cursor/rules/dooring.mdc` | `--agent cursor` |
| Windsurf | `.windsurf/rules/dooring.md` | `--agent windsurf` |
| Cline | `.clinerules/dooring.md` | `--agent cline` |
| GitHub Copilot | `.github/copilot-instructions.md` | `--agent copilot` |
| Gemini CLI | `GEMINI.md` | `--agent gemini` |

只需要 Python 3.9+。加 `--schema` 才需要 `jsonschema`（`pip install jsonschema`），
其余全是标准库。

## 这是什么

- 一个 **skill**（`skills/dooring-dev/`）：告诉 Agent 什么时候该接手 h5-Dooring
  任务、DSL 长什么样、该跑哪个脚本。
- 一份**冻结的契约**：JSON Schema（2020-12）+ TypeScript 类型镜像，每个字段都
  标注了可信度。
- 三个**脚本**：校验页面或组件、脚手架新组件、（可选）探测用户自己托管的页面。
- **证据**：51 个测试、15 种属性类型对照表、5 个生成而非抓取的示例页面。

## 这不是什么

它不是官方 [DooringAI](https://dooringai.vip/)。两者只是名字相似：

| | DooringAI（官方） | 本仓库 |
| --- | --- | --- |
| 形态 | 带 AI 对话面板的云端产品 | 安装到本地的 Agent Skill 文件 |
| 运行位置 | 厂商云端，操作厂商的编辑器 | 你的 Agent，操作你自己的 h5-Dooring 仓库 |
| 产出 | 由服务发布页面 | 提交进你仓库的代码、页面 JSON、组件文件 |
| 依赖 | 厂商后端 | 无；脚本只用 Python 标准库 |
| 许可 | 商业 | MIT |

## 兼容性

契约针对 2026-12 的 h5-Dooring master 验证：React 16.12、umi 3.2.19、
Ant Design 4.7、TypeScript 4.0.2。`0.3.x` 是同代版本。

## 安装

这是 Agent Skill，不是插件包：仓库里没有 `package.json`、`cordis.patch.yml`，
用 `plugin_manager install_bundle` 装不上。把文件放到 Agent 本来就会读的位置即可：

```bash
python scripts/install_skill.py --agent dsh           # <项目>/.agents/skills/
python scripts/install_skill.py --agent claude-code   # <项目>/.claude/skills/
python scripts/install_skill.py --agent cursor        # <项目>/.cursor/rules/
python scripts/install_skill.py --agent codex         # <项目>/AGENTS.md
python scripts/install_skill.py --agent all --dry-run
```

`--scope user` 装到用户级目录（若该 Agent 支持）。

| Agent | 读取位置 | 说明 |
| --- | --- | --- |
| DeepSeek Harness | `.agents/skills/` 或 `.dsh/skills/` | 原生 skill 加载器，本仓库已实测 |
| Claude Code | `.claude/skills/` | 同一套 skill 格式 |
| Codex | `AGENTS.md` | 规则文件回退 |
| Cursor | `.cursor/rules/*.mdc` | 带 `globs`/`alwaysApply` 的适配文件 |
| Windsurf | `.windsurf/rules/*.md` | 带 `trigger: model_decision` |
| Cline | `.clinerules/*.md` | 适配文件 |
| GitHub Copilot | `.github/copilot-instructions.md` | 适配文件 |
| Gemini CLI | `GEMINI.md` | 适配文件 |

所有适配文件由 `adapters/_core.md` 渲染，CI 用 `--check` 防止漂移。详见
[`docs/agent-compatibility.md`](docs/agent-compatibility.md)。

skill 用相对路径引用自己的 `references/` 与 `scripts/`，请整目录安装。

## 60 秒看懂契约

页面的骨架是 `pageConfig` + `tpl`，五个最容易踩的坑：

1. `editableEl` 就是序列化后的 `editData`——同一个数组，键名不同。
2. 每个 `editableEl[].key` 必须是 `config` 的键，且并集等于 `config` 的键集——
   不能有孤立的控件，也不能有面板看不见的隐藏属性。
3. `point.h` 必须等于 `item.h`，`point.x + point.w` 不超过 24。
4. `editableEl[].type` 只有 15 种，不是接口里的 17 种（属性面板产不出
   `FileList` 和 `InteractionData`）。
5. 一格画布是两像素：`h: 40` 大约 190px 高。

完整清单见 `references/dsl-structure.md`；schema 里每个字段都用 `x-confidence`
标注了可信度。

## 脚本

三个脚本都向 stdout 打印一个 JSON 对象，退出码 0（通过）/1（有错误）/2（用法
错误或请求被拒）。

```bash
python skills/dooring-dev/scripts/validate_dsl.py --input page.json --schema
python skills/dooring-dev/scripts/validate_dsl.py --component src/materials/base/MyCard
python skills/dooring-dev/scripts/scaffold_component.py --name CouponCard --category base \
  --props "title:text,amount:number@0-999,code:text" --out src/materials
python skills/dooring-dev/scripts/fetch_dooring_api.py \
  --base-url https://example.com --path /api/v0/visible/my-page
```

## 示例与验证

`examples/` 提供三个端到端场景（生成页面 / 新增组件 / 修复页面），每个都带
可复现命令与预期输出。

最近一次本地运行（Windows 11、Python 3.13）：

| 检查 | 结果 |
| --- | --- |
| `aigent validate skills/dooring-dev` | ok |
| `aigent score skills/dooring-dev` | **100/100** |
| `aigent test skills/dooring-dev` | **8/8** |
| `pytest tests` | **51 passed** |
| 脚本覆盖率 | **80%**（门槛 70%） |

## 已知限制

- **没有在真实编辑器里跑过**：契约来自源码与类型声明，不是端到端实测。
- **示例页面是自造的**：结构合法、已通过校验，但未经 h5-Dooring 渲染。
- **上游可能已变**：审计日期 2026-12，信任更新后的 master 前请重跑审计。
- **本机只验证了 Windows**；CI 覆盖 Ubuntu，未验证 macOS。
- `fetch_dooring_api.py` 是探测器，不是客户端：不刷新 token、不碰 `/vip/*`、
  除四条编辑器写路由外不写任何东西。

## 许可

MIT，见 [LICENSE](LICENSE)。h5-Dooring 本身是 GPL-3.0，本项目不分发、不内嵌
其任何代码或文档正文。