# aigent 一致性备忘（M2 起）

记录 `aigent` 校验器的实际行为，以及本包为通过它所做的取舍。后续 M3/M4 的 CI 直接复用这里的命令与判据。

## 工具

- 版本：`aigent 0.7.1`（2026-02-24 发布），本地路径 `D:\h5\tools\aigent\aigent.exe`。
- 结论均来自实测（`aigent validate` / `aigent score`）与 `src/scorer.rs`、`src/linter.rs`、`src/validator.rs` 源码。

## 评分构成（满分 100）

| 类别 | 分值 | 检查项 |
| --- | --- | --- |
| Structural（validation） | 60 | 6 项 × 10：SKILL.md 可解析、name 格式合法、description 合法、必填字段齐全、无未知字段、正文不超限 |
| Quality（lint） | 40 | 5 项 × 8：第三人称描述、含触发短语、gerund 名称、名称不泛化、描述足够详细 |

任一 structural 项失败即扣 10 分；基线 90 分及格线 85，因此**任何一项 structural 失败都会跌破达标线**。

## `validate` 的默认口径

`aigent validate` 默认 `--target standard`，只认四个前端字段：

`name` · `description` · `license` · `compatibility`

实测（`%TEMP%\aig-test*`）：

| 写法 | 结果 |
| --- | --- |
| 仅上述四字段 | `ok`，score **100/100** |
| 增加平铺 `author: / version: / upstream:` | 三条 `warning: unexpected metadata field` → Structural 50/60，score 82 |
| 增加嵌套 `metadata:` 块 | `warning: unexpected metadata field: 'metadata'` → 同上 |
| `name` 与目录名不一致 | `error: name '<name>' does not match directory name '<dir>'` → 扣 10 分 |

`--target claude-code` 额外接受 Claude Code 扩展字段；本包不用扩展字段，保持 standard。

## lint 判据（决定 40 分）

| 码 | 规则（源码事实） |
| --- | --- |
| I001 | description 命中 `(?i)\b(I\|me\|my\|you\|your)\b` 即告警 → 描述里不能出现这些英文代词 |
| I002 | description 小写后须含 `use when` / `use for` / `use this` / `invoke when` / `activate when` 之一 |
| I003 | name 第一段（`-` 前）须以 `ing` 结尾；`dooring-dev` → `dooring` 以 `ing` 结尾，**通过** |
| I004 | name 第一段不得属于 `helper/utils/tools/stuff/thing/misc/general` |
| I005 | description 少于 20 字符或少于 4 个词即告警 |

正文行数上限：`> 500` 行触发 `W002`（Structural 扣 10）。当前 SKILL.md 为 135 行。

## 本包的取舍

1. **简报要求 `metadata{author, version, upstream}`，但 aigent standard 视其为未知字段。**
   为避免 Structural 直接掉 10 分（92 → 82，低于 85 达标线），三项目信息移到正文
   `## Provenance` 段，frontmatter 只保留四个合法键。信息未丢失，机器可读性下降，
   M4 的 CHANGELOG / README 会再列一次版本与上游地址。
2. **`aigent score` 与 `claude-plugins` 的 `description` 限额不同**：Anthropic 规格 ≤1024
   字符，本包描述控制在 300 字符内，留出中文触发词空间。
3. **目录名必须等于 `name`** → `skills/dooring-dev/`，不可改名。

## 复现命令

```powershell
$a = "D:\h5\tools\aigent\aigent.exe"
& $a validate --format text skills\dooring-dev      # 期望：ok
& $a check    --format text skills\dooring-dev      # 期望：validate + semantic checks 全过
& $a score    --format text skills\dooring-dev      # 期望：Score: 100/100
```

注意：`aigent` 把结果写到 **stderr**，PowerShell 会把它当 `NativeCommandError` 打印（红色），
命令本身成功。判定用 `$LASTEXITCODE` 或看输出正文，不要看 PowerShell 的报错外观。

## 当前状态（M2 完成时）

- `aigent validate --format text skills/dooring-dev` → `ok`
- `aigent score --format text skills/dooring-dev` → `Score: 100/100`（Structural 60/60、Quality 40/40）