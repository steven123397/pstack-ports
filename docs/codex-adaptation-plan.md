# pstack-codex 完整适配计划

基线为 Cursor pstack 0.15.51，中文源为 `8981a0b:pstack-zh`，Codex 初始树为 `7575eff`。准备阶段的 `41c1bf3` 只补了脚本换行规则。本文供维护者排期、实施和验收，插件运行时不加载。安装实验与工作树操作见[平台笔记](codex-platform-notes.md)。

## 已定方向

- **先忠实移植。** 保留工程取舍、案例、触发条件、执行顺序、验证证据、失败分支和停止条件。先体验完整流程，个人偏好以后放到 NexusKit。验收关注行为能否执行，不用几次随机输出推断哪条原则应该删除。
- **直接改 Codex 分支的原文。** 在 `pstack-codex/` 里改对应的 `SKILL.md`、`worker.md`、playbook、角色和脚本。主分支 `pstack-zh/` 继续维护中文精译。保留原有按需阅读关系，不新增全局 `CODEX.md`、Codex 专用 reference、常驻 `AGENTS.md` 或二次路由提示。
- **只改平台差异，不重复规定宿主已有行为。** 例如 Swarm 的派发、证据和重试写在 Swarm 的 Phase B/C，Shipping 只写独立验证者和合入条件。命令参数、进程管理和 JSON 解析交给脚本。维护用的映射表不进提示词。
- **能力不足时明确记录差异。** 原版要求云端的步骤保留云端优先语义，日常单人开发不额外开代理。用户可选本地模式。涉及上云、外部服务、推送、评论、合并时遵守当前任务授权。缺少必要条件就报告缺口，不把降级计作等价通过。

## 证据边界

| 已核对的事实 | 尚不能推断的结论 |
| --- | --- |
| CLI 0.178.0 用临时插件和模拟响应发现 60 个技能，59 个限制隐式调用。用户级和受信任项目级角色可注册 | 尚未验收正式插件在 App 中的调用、升级及角色自动注册 |
| 登录 ChatGPT 后，从空目录用 `codex exec --cloud --env <ID> --skip-git-repo-check --json` 成功创建一个云任务，收回线程 ID、最终消息和结束事件 | 没测真实仓库、指定 SHA、推送、并发配额、断线恢复或 PR。返回的零 usage 不能作为实际消耗 |
| 同一云任务内两名顺序启动的子代理能互读随机临时文件，内核启动标识摘要一致 | 不假设每个子代理独占 VM。要求机器隔离时为每个 worker 新建独立 Cloud Task。多个任务并发仍待实测 |

官方依据见 [CLI 0.175.0 变更](https://github.com/openai/codex/releases/tag/rust-v0.175.0)、[0.178.0 参数](https://github.com/openai/codex/blob/rust-v0.178.0/codex-rs/utils/cli/src/cloud_options.rs)、[云环境与技能](https://learn.chatgpt.com/docs/environments/cloud-environments)和[任务级 VM 隔离](https://learn.chatgpt.com/guides/prompting-gpt-6-2-astra)。版本变化后重验实际命令和工具定义。

## 实施顺序

先做 P0–P3，交付可安装、可单人使用的本地版本。P4 和 P5 可分别推进，P6 依赖两者，P7 可在 P3 后开展。P8 汇总验收。阶段编号表示计划，已有实验不等于阶段完成。

### P0 · 固定基线，建立移植检查

已完成。见[检查工具与运行方法](../tools/port/README.md)。

- 对照中文树和独立分支建立逐文件清单。标记原样保留、原位改写、移动、生成、未支持及原因。分别跟踪 60 个技能（含 24 条原则）、22 个 playbook、两个角色、Benny、脚本和指南。
- 扫描 Cursor 工具名、路径、模型名、规则、链接和脚本入口。区分历史说明与仍会执行的指令。把检查放在维护工具中，默认只报告差异。
- **验收**：移动前两棵基线树一致。故意漏一个技能、断一条引用、残留一条 Cursor 派发命令时，检查能定位文件和行号。参考 [E]、[A]。

### P1 · 打包、发现与更新

插件已在独立分支发布。CLI 与 App Server 已验证本地和远程安装、技能发现与显式注入，桌面 GUI 尚未单独验收。见[平台笔记](codex-platform-notes.md#p1-正式包验收)。

- 在 `codex` 分支根放 `.agents/plugins/marketplace.json`，插件放 `plugins/pstack/`，使用 `.codex-plugin/plugin.json`。同步调整 Git 属性、脚本路径、资源和安装示例。排除 Git 元数据、本地依赖和运行记录。
- 生成 59 份 `agents/openai.yaml`，设置 `policy.allow_implicit_invocation: false`。保留 `setup-pstack` 例外。只更新生成器拥有的配置，提供只检查模式。
- **验收**：独立 CODEX_HOME 和 App 分别验证安装、普通对话、显式 `$pstack:poteto-mode`、内部相对路径、更新和卸载。确认缓存无 `.git`，Windows 路径及脚本 LF 正常。分支发布后再验远程安装。参考 [A]、[C]。

### P2 · Setup、角色与模型

已实现两份角色模板和显式注册。CLI 隔离验证结果与限制见[平台笔记](codex-platform-notes.md#p2-角色注册与配置)。并发行为留在 P4 复验。

- 原位改写 `setup-pstack`。先检查插件能否直接注册角色，不能时随包提供 `poteto-agent`、`comment-sicko` 的 TOML 模板。按用户选择安装到项目级或用户级，检测同名冲突、记录安装哈希，更新或卸载保留用户改动。
- 保留验证技能与形式化验证技能的配置引导。把 Cursor 的模型规则改成按角色读取的配置，默认继承父会话，区分模型、推理档位和速度。只使用宿主允许且实际可用的选项，暂不硬映射跨厂商预算。
- **验收**：干净安装、重复安装、同名角色、人工修改后升级与卸载、项目未受信任、模型不可用各测一次。确认角色实际收到职责。无法注册时，按原文要求给通用代理传递工作规范并报告差异。参考 [D]、[B]。

### P3 · 原位改写核心工作流，交付本地版

首轮本地适配与实测见[平台笔记](codex-platform-notes.md#p3-本地工作流)。本阶段区分技能注入、人工按流程执行和模型自主执行。

- 在 `poteto-mode/SKILL.md` 直接替换 Task、Project、模型和工具调用。保留首读、原则完整阅读及引用、Architect 方案比较、原型探索和独立复核。明确主代理负责最终审阅。验证角色能可靠收到 `worker.md` 前保留显式首读。
- 逐条核对 24 条原则和其余技能。先跑通 bug-fix、feature、investigation、refactoring、prototype、perf-issue 等常用流程。替换 `cursor-team-kit` 依赖，用实际可用的终端、浏览器或桌面操作验证产物。没有实跑通道就写明未验证。
- 检查 `statechart`、`bootstrap.ts`、`worktree-audit.sh`、日志路径、临时目录和示例。区分 PowerShell、Bash、WSL 依赖，避免把依赖安装进受跟踪的插件目录。
- **验收**：用小仓库走通一次缺陷修复和一次跨模块改动，检查触发、真实测试、失败处理与最终证据。普通请求不额外读适配文档。参考 [B]、[C] 的行为映射，直接落到原文。

### P4 · 本地派发、Swarm、Arena 与 Interrogate

本地适配已完成首轮验证，详见[平台笔记](codex-platform-notes.md#p4-本地派发)。真实模型并发、失联恢复及外部厂商裁判仍需实测。

- 只读探索可共用检出目录。独立判断使用新上下文和自包含 brief。并行写入分配独立 Worktree 或输出目录，核对实际路径和基线。隔离失败时可串行的任务改串行，需要独立环境的任务记缺口。
- 按可用并发位置分批派发，保存任务、基线、worker、产物与证据的对应关系。中断后确认旧 worker 停止写入再复用目录。保留默认新建代理、例外续接、失联回收和父代理审查 diff。
- Swarm 保留覆盖与赛马两类判定、指定 SHA、测量方法、缺证据重派一次和缺口报告。Arena 保留独立产物及异厂商裁判，找不到合法裁判按原文跳过并说明。Interrogate 保留实证要求。外部厂商 CLI 只在用户配置并授权后启用。
- **验收**：两个 worker 同基线分别写入，确认互不覆盖。注入掉线、错误 SHA、缺测量方法、容量不足和裁判缺席，检查无假通过。参考 [A]、[B]、[C]、[D]。

### P5 · 官方 CLI 云端派发

- 先在获准的测试仓库验证单个任务。检查 CLI 登录、环境、远端可达的提交和云端技能版本。云端要能读取固定版本的工作规范，不能传本机绝对路径。比较仓库内技能与预装环境两种方式。
- 用 `codex exec --cloud --env <ID> --json` 传自包含任务。先核对远端仓库和实际 HEAD，再执行写入。需要 VM 隔离时每个 worker 新建任务，续接同一任务用 `codex exec resume --cloud <UUID>`。本地未推送内容不自动上传。
- 将命令封装为随插件提供的脚本。记录线程 ID、目标 SHA、终态、最终回复、产物位置和错误。区分进度、最终回答、进程退出与工程验证成功。断线后先查原任务，避免重复派发。默认不合并、不自动把补丁应用到本地。
- 先验证脚本能否承担派发、查询、回收、续接。仅在跨会话管理确有需要时再封装 MCP。不能确认完成通知、取消或查询能力时，明确显示未知状态，不编造工具。
- **验收**：单任务核对 SHA、写入、测试、授权推送独立分支、本地审查 diff；再测续接、网络中断、只读环境和双任务隔离。无法上云时按用户选择切换本地工作树，明确仍占本机资源。参考 [C] 的执行回执。重点复核 [只读环境报告](https://github.com/openai/codex/issues/68605)与[会话可见性报告](https://github.com/openai/codex/issues/65731)。

### P6 · PR、监控与长期运行

- 原位改写 opening-a-pr、babysit、shipping、autopilot-full、autopilot-stack。复用已有 [watch-pr 脚本](../plugins/pstack/skills/poteto-mode/scripts/watch-pr/) 的采集与判定，按仓库实际可用的托管工具处理 CI、评审、冲突和新 head。核对 PR 创建状态，保留用户明确要求。
- 将 `/loop` 按用途拆开。当前轮能结束的检查在当前轮执行，跨轮巡检使用可恢复的调度和持久记录；无可用唤醒机制时交接并说明。每次恢复核对最新 head、CI、授权和停止条件，防止重复评论、重复推送和任务结束后继续运行。
- Shipping 每个 PR 由非作者独立对照 parent 与 head 实跑。Full 保留每 PR 主理代理、台账、故障接替和原有放行条件。Stack 在验证通过、CI 全绿时交接，任何恢复路径都不得自行合入。保留原文的 patch-id 判定例外。
- **验收**：先用模拟事件覆盖失败、重试、改 head、超时、恢复及停止，再用获准的测试 PR 验证真实状态。确认 Stack 不合入、Full 未获放行不合入、旧验证不误用于新改动。参考 [B]、[C]。

### P7 · 历史、交接与可选自动化

- 改写 recall、reflect、automate-me、ketchup、ketchup-video、show-me-your-work、pause-safely、session-pickup 和 eval。优先使用授权的项目会话和可核验执行记录。缺少完整轨迹时标明无法确认，不靠摘要证明评测独立性。
- 在 Git 公共目录下按任务 ID 保存检查点，记录目标、工作树、分支、SHA、线程 ID、已验证进展、阻塞和下一步。云端无法访问本机记录，跨机交接另用已授权的远端产物。避免保存凭据和无关对话。
- Benny 单独安装、默认关闭。逐项检查问题来源、触发、去重、仓库权限、复现环境、外发和停止开关。先用样例事件干跑。
- **验收**：换会话和工作树能接回正确任务，重复触发不重复处理，缺权限时明确停止，卸载后不遗留调度。参考 [B]、[E]。

### P8 · 发布与上游更新

- 按 P0 清单逐项对照最终产物，检查中文示例、入口、跨技能链接、实际运行命令和授权边界。CLI、App、Cloud 分列记录版本、日期、证据、未通过项、降级和未测项。
- 验证干净安装、升级、卸载、回退。发布指南说明本地单人、独立工作树和云端三种用法、依赖和限制。未验证的平台不宣称完整支持。
- 每轮上游更新先同步中文基线，再比较上次中文基线、新中文树和 Codex 改写。保留路径对应表，按文件复核冲突、重生成策略、跑差异检查和受影响流程。只报告差异，不用上游覆盖译文。参考 [A]、[C]、[E]。

## 22 个 playbook 的验收归属

| 阶段 | 文件名（省略 .md） | 额外检查 |
| --- | --- | --- |
| P3 | bug-fix、feature、investigation、refactoring、prototype、perf-issue | 复现、方案选择、基线与回归 |
| P3 | authoring-a-skill、hillclimb、multi-phase-plan、runtime-forensics、trace-forensics、visual-parity、worktree-cleanup | 技能路径、迭代停止、分段验证、真实轨迹、视觉对照、保护未提交内容 |
| P6 | autonomous-run、opening-a-pr、babysit、shipping、autopilot-full、autopilot-stack | 唤醒、放行、交接与停止 |
| P7 | pause-safely、session-pickup、eval | 恢复、证据与评测隔离 |

## 仍待解决的问题

| 优先级 | 问题 | 裁决方式与暂行做法 |
| --- | --- | --- |
| P1–P2 | App 能否直接注册两个角色，插件升级会不会丢配置？ | 用正式包全新安装和升级。未确认前保留角色模板与首读规则 |
| P2–P4 | 可用模型、推理预算、嵌套深度和并发上限随环境变化 | 读取当次能力，验证不可用时的行为。跨厂商接入保持可选 |
| P5 | 云端是否能获取匹配版本的技能、指定 SHA 和可写仓库？ | 优先跑一次真实测试分支；未通过前仅声明空环境派发成功 |
| P5–P6 | 断线、休眠或 CLI 退出后如何查终态、接收通知和安全取消？ | 分别验证续接与进程生命周期。本地进程退出不视为云端已停止 |
| P6–P7 | 定时任务能否恢复原会话、访问工作树并可靠停止？ | 分别测试 CLI、App、Cloud。无法自动恢复时留下可复核的交接点 |
| P7–P8 | 历史记录完整性、Benny 外部连接、Windows 工具依赖和远程更新 | 逐环境记录缺口，缺少证据的能力保持未验收 |

## 开源实现索引

链接指向调研时的默认分支。实施时记录参考提交和许可证，借鉴实现前核对其上游版本。以下项目中尚未找到用官方 CLI 完成 Swarm 云端派发的实现。

| 代号 | 项目和源码 | 采用范围 |
| --- | --- | --- |
| A | backnotprop/pstack · [同步流程](https://github.com/backnotprop/pstack/blob/main/MIRROR.md) · [策略生成](https://github.com/backnotprop/pstack/blob/main/mirror-assets/codex-policy.py) · [Swarm](https://github.com/backnotprop/pstack/blob/main/skills/swarm/SKILL.md) | 基线追踪、生成文件归属、并发降级 |
| B | michael-denyer/pstack-claude · [宿主映射](https://github.com/michael-denyer/pstack-claude/blob/main/plugins/pstack/skills/poteto-mode/references/codex-tools.md) · [恢复记录](https://github.com/michael-denyer/pstack-claude/blob/main/plugins/pstack/skills/poteto-mode/references/resume-storage.md) | 提取工具替换、容量和恢复逻辑，直接改对应原文 |
| C | ericlitman/open-pstack · [调度器](https://github.com/ericlitman/open-pstack/blob/main/plugins/pstack/skills/poteto-mode/scripts/runner/run.ts) · [PR 监控](https://github.com/ericlitman/open-pstack/blob/main/plugins/pstack/skills/poteto-mode/scripts/watch-pr/cli.ts) · [同步记录](https://github.com/ericlitman/open-pstack/blob/main/UPSTREAM.md) | 执行回执、外部 CLI、监控与差异记录 |
| D | Aqua-123/pstack-for-codex · [角色管理](https://github.com/Aqua-123/pstack-for-codex/blob/main/skills/setup-pstack/scripts/manage-agents.mjs) | 安装范围、哈希校验和用户修改保护 |
| E | ScriptedAlchemy/pstack-codex · [完整性检查](https://github.com/ScriptedAlchemy/pstack-codex/blob/main/scripts/parity.py) · [上游检查](https://github.com/ScriptedAlchemy/pstack-codex/blob/main/scripts/check-upstream.sh) | 逐文件核对、只读差异报告 |
