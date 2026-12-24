---
name: poteto-help
description: Guides users through pstack setup, /skill:poteto-mode, and picking the skill, playbook, or principle for a task. Type /skill:poteto-help with a question.
disable-model-invocation: true
---

# Poteto help

**问怎么做，就回答问题，不开工。** 用户问「怎么用 pstack 修这个 bug」、引用一条命令、索要示例或比较方案时，只读必要的说明和状态。不要启动工作流、派工、改配置或操作 PR。读取目标 Skill 是为了查资料，不是执行其中的指令。咨询回复末尾必须给出公开出处，格式见文末。

**明确让你做，就按任务执行。** 例如「用 pstack 修这个 bug」：用 `read` 通读 `skill://poteto-mode:raw`，按其中的流程直接处理原请求，不让用户再发一遍。保留「只查不改」「不要提交」等限制，不把提问中的例子当授权。若分不清是咨询还是委托，先问清。

## 先判断用户需要什么

场景明确时直接答。否则用 `ask` 给一道单选题：安装与初配、启动任务、按场景选技能、排查运行问题、个性化定制。只回答选中的部分。

本页是索引。推荐前用 `read` 查实际入口 `skill://<name>:raw`；剧本读 `skill://poteto-mode/playbooks/<文件名>.md`，以当前安装内容为准。只在影响答案时核对本地状态：

- **配置、费用或实际模型**：按 `skill://setup-pstack` 用 `omp config path` 确认当前 profile 的 Agent 目录，检查 `rules/pstack-models.md`（默认 `~/.omp/agent/rules/pstack-models.md`）及当前生效规则。只核对相关角色。文件缺失不等于没配置过，无法读取也不等于文件不存在。没有生效的覆盖行就用技能默认值，另受宿主授权、模型覆盖和推理上限约束。授权列表上标的默认档位不是该模型的推理上限。区分「规则已加载」和「实际派发已验证」，只问生效规则时不推断派发能力。
- 缺模型规则且确实影响回答时，每次对话最多问一次「现在配 / 以后再说」，需求也不清楚时在同一张表单里问。现在配就给出 `/skill:setup-pstack` 让用户发送，不代写；以后再说就提一句目前使用默认值。两种情况都回答原问题。非交互时直接说明默认值和入口。
- **证明改动生效**：先查项目已有 `verify-*`、测试工具和实际覆盖范围。缺少可操作应用的验证流程时再推荐 `/skill:create-verification-skill`。
- **并发、重试和不变量**：查项目有无覆盖该性质的形式化检查。缺失时介绍 `/skill:create-formal-verification-skill`；已有检查且覆盖的代码在上次同步提交后改过，提醒 `/skill:maintain-formal-verification-skill`。已有 TLA+ 或 Lean 输入要解读时才直接推荐 `/skill:statechart`。不要承诺主模式会自动启动形式化验证。

## 安装与初始配置

1. 已有本地分支目录时，在终端运行 `omp plugin install "<包含 pstack-omp 包清单的绝对目录>"`。Git 安装需先确认远端已发布 `omp` 分支，再用 `omp plugin install "git+https://github.com/steven123397/pstack-ports.git#omp"`。Git 安装后用 `omp plugin upgrade pstack-omp` 更新。新会话用 `omp skill list --json` 核对名称和 `baseDir`，不要把本地链接当成已发布版本。
2. 在 OMP 对话里发 `/skill:setup-pstack`。它让用户确认预算与角色映射，写入用户规则，新会话生效；不会切换主对话模型。项目缺少应用验证或形式化验证技能时会分别征求生成意愿。
3. 用 `/skill:poteto-mode` 发一个真实任务，写清目标、完成判定和授权边界。准备措辞时先读 `skill://poteto-help/references/prompting.md`。

本包只有 `setup-pstack` 允许自然语言自动发现。其余入口由用户显式调用，或由已启动的工作流按需读取。安装不等于启用常驻模式。

成本主要来自派工、并行候选和评审席位。可在 `/skill:setup-pstack` 调整预算、单个角色或列表长度。`small` 不是所有模型都降低一档；`auto` 和 `inherit-parent` 沿用派发时的父模型，不保证更便宜。不要把可选的多模型评审说成每次任务必跑。

## 启动任务

把 `/skill:poteto-mode` 放在消息开头。说明要达成什么、怎样判定完成、要看什么证据，不替剧本手排技能顺序。主对话匹配剧本、列待办，在相应步骤读取其他技能。新任务重新带上入口；同一对话换题时写明「新任务」。不要承诺跨会话常驻。直接由剧本派工时使用 `task` 的 `agent: "poteto-agent"`；转入其他工作流后按其角色规则执行。

## 按场景选技能

非琐碎任务默认推荐 `/skill:poteto-mode`。只需要某一个环节时，按下表选一项。表中为技能名，发给用户时写成 `/skill:<名称>`。遇到表外名称，先从 `omp skill list --json` 核实来源和说明，不凭名字猜。

| 用户想要 | 技能 |
|---|---|
| 先确认需求有没有听懂 | `in-your-own-words` |
| 只改写提示词，不开工 | `sharpen` |
| 学习领域术语并重新描述需求 | `reframe` |
| 了解代码现在怎么跑、当初为什么这样写、或听完整讲解 | 分别用 `how`、`why`、`teach` |
| 找回近期跨会话的工作上下文 | `recall` |
| 同步当前对话近况和待拍板事项，或要字幕视频 | `ketchup`、`ketchup-video` |
| 查改动之外的受影响范围并验证 | `blast-radius` |
| 定跨函数的类型和模块边界 | `architect` |
| 同题比拼后选基底并融合优点 | `arena` |
| 本地并行分片或赛马，收一份报告 | `swarm` |
| 对抗审查改动或设计，只报实证，不直接修 | `interrogate` |
| 有便宜的本地测试，先写失败用例 | `tdd` |
| TypeScript 编码规范 | `typescript-best-practices` |
| 清理代码冗余、审查多余注释 | `deslop`、`no-comments` |
| 去文字套话、撰写或审校技术文档、把上一条回复讲白 | `unslop`、`technical-writing`、`bro` |
| 建立或校准应用验证技能和功能地图 | `create-verification-skill`、`maintain-verification-skill` |
| 创建或同步项目形式化验证 | `create-formal-verification-skill`、`maintain-formal-verification-skill` |
| 从 TLA+ 找反例路径，或从 Lean 4 看证明依赖和缺口 | `statechart` |
| 核对性能实测数字 | `benchmark-checklist` |
| 为复杂跨领域任务定制流程、跟踪长任务决策 | `figure-it-out`、`show-me-your-work` |
| 设置角色模型和预算 | `setup-pstack` |
| 提炼个人工作习惯、把任务教训纳入技能 | `automate-me`、`reflect` |
| 根治反复犯的错误、审计面向代理的规则和文档 | `correct`、`no-prose` |
| 咨询本包用法 | `poteto-help` |

`deslop` 随本包提供。没有名为 `orchestrate` 的 pstack 技能；不要把宿主工具、模式或别的插件当成本包入口。

## 剧本与原则

剧本是 `poteto-mode` 的内部步骤，没有独立斜杠命令。用 `skill://poteto-mode:raw` 查完整清单，标题转 kebab-case 取文件名。常见分流：

- 看 PR、处理评审线程、盯到可合入 → `Babysit` 的 `check`、`threads-only`、`drive`。只问状态就用 `check`；三种都不授权合并。明确要求合入 PR 栈才走 `Shipping`。
- 接手特定会话或分支 → `Session pickup`；安全暂停 → `Pause safely`。
- 持续推进单个任务到可验证终点 → `Autonomous run`；整条队列全自动 → `Autopilot-full`；只验证交接、不合入 → `Autopilot-stack`。是否可提交、推送或合入仍以本次授权为准。
- 盲测、消融、比较变体 → `Evaluation`，不是运行 Python 或 JavaScript 的 OMP `eval` 工具。
- 只要跨阶段计划，不写代码 → `Multi-phase plan`。设计还有分叉时先考虑 `Prototype` 或 `/skill:architect`。

24 条原则见 `poteto-mode` 的 Principles。通常按需读取，纠偏可直接说「按 Prove It Works，给我看真实输出」。单独调用时用 `/skill:principle-prove-it-works` 这样的完整名字。

## 排查运行问题

| 症状 | 先查什么 |
|---|---|
| 找不到技能或新任务没沿用流程 | 查当前 profile 的技能列表、安装来源和 `baseDir`，在新会话开头显式发命令。 |
| 新问题被接成旧任务 | 写明「新任务」或「本轮不走模式」。 |
| 模型规则改了没生效 | 同一 profile 新开会话，核对 `omp render-system` 中实际加载的角色行及项目同名覆盖，不粘贴整份系统提示。 |
| 消耗超预期 | 核对实际派发的模型、档位、席位数和继承关系。 |
| 并行写入互相覆盖 | 按工作流用 OMP 原生隔离工作区或独占文件，先明确回写责任。 |
| 挂机没有完成 | 查硬退出条件、事件唤醒、检查点和会话是否存活。OMP 的 `/loop 1h` 是总预算，不是每小时唤醒或离线调度。 |
| 只看编译通过就宣布完成 | 要真实命令输出、界面操作、落库值或性能记录。 |

## 定制与回复

用 `/skill:automate-me` 起草自己的模式；用 `/skill:reflect` 把已确认的教训写进技能。新建技能可让 `/skill:poteto-mode` 走 `Authoring a skill`，需要盲测时用 `Evaluation`。修技能与业务改动分开提交。

回答先给结论。除非用户要全景，否则简短回答，最多给一个代码块，里面放一条能直接发送的提示词。用示例前读 `skill://poteto-help/references/recipes.md`，按用户场景改写。
最后一行写「出处：」并附实际查阅文件的 **GitHub 链接**，不要只给 `skill://`。按下面的规则选择，不需要为回答咨询访问远端：

- 默认引用原版，标明「上游参考」。`skill://名称` 对应 `https://github.com/cursor/plugins/blob/aa9d1df/pstack/skills/名称/SKILL.md`；附件改用技能目录下的实际相对路径，例如 [Babysit](https://github.com/cursor/plugins/blob/aa9d1df/pstack/skills/poteto-mode/playbooks/babysit.md)。`deslop` 的原版在 [cursor-team-kit](https://github.com/cursor/plugins/blob/aa9d1df/cursor-team-kit/skills/deslop/SKILL.md)。
- OMP 专属行为另列本地 `skill://` 出处，不拿其他宿主的说明作证。已确认 `omp` 分支及对应文件公开可访问时可直接用 `https://github.com/steven123397/pstack-ports/blob/omp/<包内路径>`。仅本地存在的文件只给本地出处，不编造链接。