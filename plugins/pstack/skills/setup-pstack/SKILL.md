---
name: setup-pstack
description: "安装、检查、更新或移除 pstack 的 Codex 角色，配置模型和推理档位，引导项目验证。用于 /setup-pstack、配置 pstack 模型、调整 pstack 预算或修复角色发现。"
---

# Setup pstack

为 `poteto-worker`、`poteto-agent` 和 `comment-sicko` 配置 Codex 原生角色。用 Python 3.11+ 运行[管理脚本](scripts/manage_agents.py)。

## 1. 查看现状

```sh
python "<脚本>" status --project "<项目根目录>"
python "<脚本>" status --user
```

## 2. 选择作用域与模型

向用户展示当前配置并确认变更。项目级写入 `.codex/agents`，只在受信任的项目加载。用户级写入 `$CODEX_HOME/agents`，默认位于 `~/.codex/agents`。同名冲突时先核对来源。

模型和推理档位默认继承父会话，速度由宿主管理。用户要覆盖时，用 `list_agent_models` 或宿主提供的列表确认可用组合。不可用时请用户重选。安装或更新时用 `--available MODEL` 或 `--available MODEL:EFFORT` 传入已核实的组合，可重复传入。

首次配置推荐按[任务分级](../poteto-mode/SKILL.md#subagents)。用户选择分级后，确认宿主列出 6.2 Sol high，使用下方 `--tiered` 命令，把 MODEL 替换为列表中该模型的实际 ID。它只将 `poteto-worker` 设成 Sol high，保留另外两个角色已有的覆盖。若用户希望复杂任务跟随主会话，检查 `poteto-agent` 是否有旧覆盖。普通更新省略 `--tiered`，为所有保留的覆盖传入对应的 `--available`。关闭分级时对 `poteto-worker` 使用 `--model inherit`。

## 3. 安装、升级或移除

以下以项目级为例。用户级将 `--project "<项目根目录>"` 换成 `--user`。

```sh
python "<脚本>" install --project "<项目根目录>"
python "<脚本>" install --project "<项目根目录>" --tiered --available MODEL:high
python "<脚本>" install --project "<项目根目录>" --role poteto-agent --model MODEL --effort EFFORT --available MODEL:EFFORT
python "<脚本>" install --project "<项目根目录>" --role poteto-agent --model inherit
python "<脚本>" remove --project "<项目根目录>"
```

重跑安装会同步模板。脚本保留外部配置和手改文件，有冲突时返回 1。卸载插件前先移除不再需要的角色。

## 4. 确认生效

告知变更和保留项，新会话中检查角色。

## 5. 询问是否需要本地验证 `skill`（可选）

检查当前项目是否已经有能实操运行真实应用做验证的手段（比如 `verify-*` `skill` 或现成的测试 `harness`）。如果没有，只问一次：「要不要给项目生成一个本地验证 `skill`，让代理能像真实用户一样操作应用来证明改动有效？我可以用 `$pstack:create-verification-skill` 帮你生成。」用户同意就调用 `$pstack:create-verification-skill`（自动按 pstack 的实际安装位置解析，无论在工作区、用户目录还是插件目录里）；不同意就直接跳过，不要反复推销。

## 6. 询问是否需要形式化验证 `skill`（可选）

检查当前项目是否已经有形式化验证 `skill`（能针对代码跑模型检测器、定理证明或其他形式化验证工具的项目级 `skill`）。如果没有，只问一次：「要不要生成一个形式化验证 `skill`，让代理证明核心不变量在作用域内的所有情况下都成立，而不只是单测覆盖到的那几条路径？我可以用 `$pstack:create-formal-verification-skill` 帮你生成。」用户同意就调用 `$pstack:create-formal-verification-skill`（同样按 pstack 的实际安装位置解析）；不同意就直接跳过，不要反复推销。
