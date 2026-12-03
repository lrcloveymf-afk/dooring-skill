# 本地开发环境与工具链备忘

> 记录本机（Windows）跑通 `dooring-skill` 各阶段验收所需的环境事实。
> CI（GitHub Actions）使用标准 `pip install`，不受本文影响；本文只描述本机特殊情况。

## 1. Python

| 项 | 值 |
| --- | --- |
| 解释器 | `C:\Users\LRC\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe` |
| 版本 | 3.12 |
| 包安装位置 | `D:\h5\.pylibs`（**仓库外**，不提交） |
| 使用方式 | 设 `PYTHONPATH=D:\h5\.pylibs`，或脚本内 `sys.path.insert(0, ...)` |

## 2. `pip` 在本机不可用的原因

- `pip install jsonschema` 会**长时间挂起**后报 `Could not find a version that satisfies the requirement`。
- 但同一台机器上 `urllib` / `node fetch` 访问 `pypi.org` 均返回 200，说明**网络可达，是 pip 自身的问题**（解析阶段卡住）。
- 因此本项目用 `D:\h5\tools\install_wheels.py` 直连 PyPI JSON API 下载 wheel 并解压安装，不依赖 pip。

```powershell
& $py D:\h5\tools\install_wheels.py D:\h5\.pylibs attrs referencing rpds-py jsonschema-specifications jsonschema
```

## 3. Windows 下的编码坑（必读）

`jsonschema` 官方 CLI 用**系统默认编码**（本机为 GBK）打开 JSON 文件，含中文的 DSL 会直接 `UnicodeDecodeError`。**必须加 `-X utf8`：**

```powershell
$env:PYTHONPATH="D:\h5\.pylibs"
python -X utf8 -m jsonschema -i page.json references\dooring-dsl.schema.json
```

- `python -m jsonschema` 已被上游标记 deprecated，但仍可用；后续若换 `check-jsonschema`，需保证同样带 UTF-8 模式。
- 本项目自己的脚本一律显式 `encoding="utf-8"` 读写，不依赖 locale。

## 4. 已安装依赖

| 包 | 版本 | 用途 |
| --- | --- | --- |
| jsonschema | 4.26.0 | M1 契约校验、`validate_dsl.py` |
| attrs / referencing / rpds-py / jsonschema-specifications | 随 jsonschema 依赖 | — |

M3 需要的 `pytest` 尚未安装，届时用同一脚本安装。

## 5. 其他工具

| 工具 | 路径 / 状态 |
| --- | --- |
| Node | `...\dependencies\node\bin\node.exe`（v24），PATH 中不可见 |
| pnpm | `...\dependencies\pnpm\bin\pnpm.mjs` |
| git | 2.49.0，可用 |
| aigent | 尚未安装（M2 用预编译二进制） |
| Rust 工具链 | 无，也不需要 |