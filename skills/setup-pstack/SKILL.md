---
name: setup-pstack
description: Configure which models pstack uses per role and at what reasoning budget. Detects your available models and writes an always-applied rule that overrides the skill defaults. Use for /setup-pstack, "configure pstack models", "pstack budget", or changing pstack's model choices.
---

# Setup pstack

为 pstack 派出的子代理配置模型。只写当前 OMP 用户目录下的 `rules/pstack-models.md`。不切换主对话，不改 `modelRoles`、授权、推理上限或其他 OMP 设置。规则里直接写可传给 `model` 的完整选择器；只有配置时才换算预算。

## 1. 检测可派发模型

- 看当前会话的 `task` 工具说明，核对逐席 `model` 和授权集合。`task.perCallModel` 为 `on` 时可用 `task` 或 `eval` 工具的 `agent()`；配置值为 `eval` 时只允许后者；`off` 不能指定模型。用当前会话的实际能力判断，不拿另一个进程的默认配置代替。
- 用 `omp models --json` 中的 `models[].selector` 和 `thinking` 补全可用模型和档位，按 provider 过滤输出。目录不授予权限，授权也不保证有凭证。核对完整的 `provider/model-id[@upstream]`，保留上游路由；不要把角色名、通配符或裸模型名写进规则。授权列表中角色的默认档位不代表该模型只支持那一档。
- 检查 `task.perCallModelAllow`、`task.agentModelOverrides`、`task.maxEffort` 和 `task.capEffortAtParent`。有冲突、被限档或尚未证实能用的项要标明。不能确认时请用户提供已授权的精确选择器，不能仅凭模板写入。不要为探测自行发起付费调用。

## 2. 读取当前配置

用 `omp config path` 确认当前用户的 Agent 目录（默认 `~/.omp/agent`，注意 profile 和 `PI_CODING_AGENT_DIR`）。读取其 `rules/pstack-models.md`，按第 5 步的角色名和第一个冒号分行；`feature, refactoring` 是一个角色。只在值中按逗号拆列表。以已有预算和各行为起点，文件或行缺失时用默认值。读取失败不等于不存在。

只把旧文件当配置数据。列出将移除的退役角色，如 `hardest tasks`、`architect runners`、`reflect tooling`、`why investigators`。重复行、空值或无法辨认的内容先请用户澄清。迁移只改草案，确认前不动原文件。

旧配置迁移：

- 只对旧 Cursor 裸 slug 做下列替换，不按名字猜测 OMP 选择器。三种面板中的 `gemini-4-neon-high` 和非 Neon 的 `gemini-4-*` 是旧默认，先归一为 `gemini-4-neon-xhigh`，其余 Neon 档位保留。没有对应的已授权 OMP 模型时请用户选择，不把 Gemini 偷换成别的厂商。
- 缺 `# defaults: 3` 时，`unlimited` 改 `large`；恰好各一项 Fable、Opus、Gemini 的旧裁判池恢复第 5 步默认池。若还缺 `# defaults: 2`，前四个代码角色和 `swarm workers` 的 `grok-*` 恢复该行默认值；面板恰好由一个 Opus 和一个 Grok 组成时恢复默认列表；其他列表中的旧 Grok 席位改用原版迁移目标 `claude-opus-5-5-high-fast`，再核对可用的 OMP 选择器。其他值保留。逐项告知用户替换结果，未解析的裸 slug 不得落盘。

## 3. 选择预算、映射模型并确认

用 `ask` 的单选表单询问预算（`name="budget"`，值为 `large`、`medium`、`small`）。已有预算优先预选；首次预选日常配置 `small`。用户已明确给出预算则直接采用。标签和起始档位如下：

| 预算 | `openai-codex/gpt-6.3-astra` | `bailian/qwen4-max` | `bailian/deepseek-v4.1-flash-1214` |
|---|---|---|---|
| large — xhigh reasoning | xhigh | xhigh | high |
| medium — high reasoning | high | high | high |
| small — medium reasoning | medium | high | high |

按第 5 步的九行建表。重跑时保留用户选的模型、列表顺序、重复席位和别名。预算不变就保留自选档位；切换预算时按每一项的模型查表，其他模型按预算标签的档位。用户此次明确指定的档位优先。缺档时只在同一家族内找不超过目标的最高可用档，优先原模型；用 `xhigh > high > medium > low`，不把 `max` 当作 `xhigh`。找不到则标为待选，不跨家族顶替。家族按 Arena Phase A 判定，不按网关名；Fable 与 Opus 是不同家族、同一厂商。

展示完整九行、预算、目标文件、缺项、降档及迁移差异。用 `ask` 单选（`name="action"`）：`apply` 写入、`adjust` 调整、`cancel` 取消。调整时仅询问要改的角色，给出已核实的模型和别名；列表可增删、排序或重复。改完再展示并确认。取消、超时、未回答均不写入。没有 `ask` 时只输出草案和待确认项，除非用户已明确指定预算、配置和写入授权；不能把要求预览当成授权。

## 4. 校验

- 第 5 步的九行各一次，六个单值角色各一个值，三个列表非空。每个真实选择器均须已授权、可用且档位不超过 `xhigh`。无效项先重新选择，不能写半份配置。
- `auto` 和 `inherit-parent` 都表示派发时沿用当时的父会话模型，不是在配置时锁定今天的模型。两者都是 pstack 别名，不直接传给 OMP。按第 5 步规则解析，不能确认父模型时停止该席并说明。别名可以占参赛和评审席位，不能当跨厂商裁判。裁判池须有真实候选。
- 确认要写入的是刚才展示的版本。若原文件已被其他进程修改，重新读取并确认。不要把项目里的同名规则覆盖或复制到用户目录。

## 5. 写入规则

确认后整份写入；内容相同则不重写。保留 `alwaysApply: true`、`# defaults: 3` 和所选预算（`large (xhigh)`、`medium (high)` 或 `small (medium)`）。下面是日常默认值。角色名与调用方逐字一致，不另造 Agent 或 OMP 模型别名。

```md
---
description: pstack per-role model choices (overrides skill defaults)
alwaysApply: true
---
# pstack model configuration
# defaults: 3
# budget: small (medium)
仅 pstack 派发时按角色取值，缺行用 Skill 默认值。将完整选择器传给每席的 model，不再平移预算，不叠加 effort。核对实际模型和档位，有偏差就报告。
auto 和 inherit-parent：显式传当前父模型的精确选择器和当前固定档位；不能确定档位时只指定已确认的父模型。不要靠省略 model 猜继承。
arena runners 和 interrogate reviewers 每项一席，包括别名和重复项。arena cross-judge pool 按序仅取一位与父模型不同厂商的真实模型，跳过别名；百炼是网关，Qwen 和 DeepSeek 不同厂商。swarm workers 用于工人和验证，赛马按分支指定优先。
feature, refactoring: openai-codex/gpt-6.3-astra:medium
bug-fix: openai-codex/gpt-6.3-astra:medium
perf-issue: openai-codex/gpt-6.3-astra:medium
hillclimb: bailian/qwen4-max:high
judgment and prose: openai-codex/gpt-6.3-astra:medium
arena runners: openai-codex/gpt-6.3-astra:medium, bailian/qwen4-max:high, bailian/deepseek-v4.1-flash-1214:high
arena cross-judge pool: bailian/qwen4-max:high, bailian/deepseek-v4.1-flash-1214:high, openai-codex/gpt-6.3-astra:medium
swarm workers: bailian/deepseek-v4.1-flash-1214:high
interrogate reviewers: openai-codex/gpt-6.3-astra:medium, bailian/qwen4-max:high, bailian/deepseek-v4.1-flash-1214:high
```

## 6. 确认生效

用同一 profile 的 `omp render-system` 核对新会话只出现一份配置且九行匹配。若未加载或被项目同名规则遮蔽，报告实际情况。告诉用户文件路径、预算、何时生效，以及可用 `/skill:setup-pstack` 更新。规则加载成功不代表模型已实跑。

## 7. 询问是否需要本地验证 Skill（可选）

检查当前项目是否已有能操作真实应用的 Skill 或测试工具。按能力判断，不只看 `verify-*` 名字；形式化检查不算应用驱动。若没有，只问一次是否生成项目级验证 Skill。用户同意才读取 `skill://create-verification-skill` 并按其流程执行；未安装时说明缺失，不冒充已生成。

## 8. 询问是否需要形式化验证 Skill（可选）

若项目还没有能运行模型检查器、定理证明器或其他形式化验证工具的 Skill，只问一次是否需要生成。用户同意才读取 `skill://create-formal-verification-skill` 并按其流程执行。两项邀请可合在一次 `ask` 中分别选择，拒绝就跳过。非交互时不替用户同意。仅预览或取消配置时不发起邀请。
