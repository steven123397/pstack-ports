# Codex 中文移植记录

## P8 本地版验收

2026-12-22，Windows，基线 pstack 0.15.51。按[适配计划](codex-adaptation-plan.md)验收本地执行范围。

| 范围 | 证据与结果 | 未覆盖 |
| --- | --- | --- |
| 本地 CLI 0.178.0 | [临时市场测试](../tools/port/README.md#发布前检查) 从 P6 安装，在相同版本号下重新添加当前包并逐文件核对，卸载后回退到 P6，确认新增脚本消失，最后卸载并移除市场 | 本轮没有发布或更新远程市场 |
| 桌面 App 26.1215.9514.0 | 核对本机安装版本。P1 的 App Server 测试见下文 | 桌面选择器、升级刷新、定时唤醒和无人值守操作未实测 |
| 文件清单 | 643 个源文件均有映射，含 60 个技能、24 条原则和 22 个 playbook。策略检查、相对链接、标题锚点无新增问题 | 历史 Claude Code 对照页、插图原文和 TypeScript 同名函数有保留命中 |
| 行为 | 25 项 Python 测试通过。P1 回环测试区分显式和隐式调用，本轮核对 59 份显式策略。输入不全不会覆盖交接，未确认权限的模拟事件停止，独立进程切换工作树后能恢复任务 | 缺少会话工具时的人工交接、真实模型触发准确率、跨厂商评测未实测 |
| 工作流 | P6 的 60 项 Bun 测试和类型检查通过。P7 两阶段领取使用离线样例 | 没有执行真实 PR 写操作、Slack 外发、工单创建或部署 |

[维护工具](../tools/port/README.md) 的三方对照已用 `main:pstack-zh` 运行，本次与固定基线无差异。另用构造的新增、删除、改写和本地冲突测试输出。

## P7 本地历史和可选任务

[交接脚本](../plugins/pstack/skills/poteto-mode/scripts/checkpoint.py) 在 Git 公共目录的 `pstack/handoffs/` 下按任务存储，先原子替换记录再更新最近任务索引。换 worktree 仍可按 ID 接续，独立克隆没有这些本地记录。线程 ID 用于索引，缺少会话工具或原始轨迹时只认能核实的证据。

[Benny](../plugins/pstack/automations/benny/README.md) 需要另行配置。安装插件不会建立调度。领取记录按仓库、阶段、频道和根消息去重，保存在 Git 公共目录。权限由执行任务的代理核实，脚本只检查声明和事件字段。模拟测试覆盖跨工作树接续、未完成输入、缺少预检、频道错误、回复和重复领取。未连接 Slack、工单系统或真实定时任务。

## P6 本地 PR 工作流

六份 playbook 共用已有的本地派发和 Git 工作树。单次检查用 `--status-only`，持续监控由 watch-pr 轮询。跨轮任务优先用当前会话的 heartbeat，缺少唤醒机制时留下交接点。Stack 将禁止合入写进恢复记录，Full 保留独立验证和操作者放行。

监视器的检查汇总解析、按 PR 和 head 复查及相关测试改编自 [open-pstack 7e15f0f](https://github.com/ericlitman/open-pstack/tree/7e15f0fd2abed79d0161813eafdce5b42f08a8b9/plugins/pstack/skills/poteto-mode/scripts/watch-pr)，其上游为 0.15.50，沿用 [MIT 许可](../plugins/pstack/LICENSE)。保留本项目的 Bun 依赖缓存和 Windows 入口。GitHub 明确返回没有汇总时标为 `no-checks`，有汇总但读不到记录或分页中断时仍报查询失败。

Windows 上 Bun 1.4.4 的 60 项测试通过，覆盖超时、重试、head 变化后 CI 迟到、原队列重启和停止。严格类型检查和 CLI 帮助通过。未在真实 PR 上评论、推送或合入，未运行真实定时唤醒或验证无人值守接替。

## P5 云端调研归档（暂缓）

本版只在本机执行。云端能力留待独立项目评估，已移除试验脚本。两次实验使用已登录 ChatGPT 的 CLI 0.178.0，从空目录发起 `codex exec --cloud --env asenvcfg_base --skip-git-repo-check --json`。

- 首次实验收到线程 ID、最终回答和结束事件。同一任务的两名子代理能互读临时文件，不能假定子代理各有独立虚拟机。
- 第二次针对已推送的 codex 分支 `f0fa7d5`。CLI 在收到进度后报 `Cloud stream ended` 并以 1 退出。App 通过 `read_thread` 查原线程，先显示执行中，随后完成。云端报告仓库、HEAD、worker.md 的 Git 对象均匹配，临时文件读写和清理成功，4 项包测试通过，工作树干净。没有推送。
- 原型用本地回执关联线程、目标 SHA、最终回复和产物，区分 CLI 退出与工程验证。续接只做过模拟。未验证独立 MCP 能否读取原线程、主动通知、取消、双任务隔离及远端推送。后续若重启，优先验证断线后的只读查询。
- 候选设计参考 [Qoder 的运行中追加指令](https://docs.qoder.com/cloud-agents/api/sessions/events/send)和[事件流恢复](https://docs.qoder.com/cloud-agents/api/sessions/events/overview)。原生子代理与 Cursor 的委派方式可作交互参考。

官方依据见 [CLI 0.175.0 变更](https://github.com/openai/codex/releases/tag/rust-v0.175.0)、[0.178.0 参数](https://github.com/openai/codex/blob/rust-v0.178.0/codex-rs/utils/cli/src/cloud_options.rs)。版本变化后重验实际命令和工具定义。

## P4 本地派发

本地模式在原技能中说明派发差异。Swarm 保留原版的证据、重试和缺口判定。Arena 缺少异厂商裁判时由主会话选基底。Interrogate 使用带未提交改动的副本。

[工作树脚本](../plugins/pstack/skills/poteto-mode/scripts/isolate.py)的四项测试覆盖同基线写入隔离、指定范围的快照、无效输入和后续批次基线漂移。快照在本地 Git 对象库写入内容，保留创建的工作树供复查。真实模型并发、跨厂商评分和 P2 中的偶发并发阻塞仍待实测。

## P3 本地工作流

Windows，codex-cli 0.178.0，Node 24.15.0，Bun 1.4.4，Java 17，TLC 1.7.4。测试依赖和运行产物位于仓库之外。复验命令见[维护工具](../tools/port/README.md)。

- 本地市场安装后可见 60 个顶层技能。回环提供方捕获到的 poteto-mode 注入文本在原则索引中途截断，末尾路由没有进入输入。已把完整读取提示和路由前置。复测普通消息没有载入正文，显式的修复和新增功能请求都包含首读要求、两个流程入口和实跑规则。此项验证输入内容，不证明模型一定遵守。长技能 poteto-help 和 statechart 同样提示按实际路径读完。
- 17 项维护测试通过。24 条原则逐文件对照中文基线，除 P1 迁移的调用策略字段外保留全文。六个常用入口检查了文件解析与旧平台依赖。工作树审计在带空格和方括号的路径上验证了缺失会话信息、近期活动、未跟踪文件三个分支。
- 按 Bug fix 手工走查临时 Git 仓库中的 Python CLI。输入 `5 -2` 预期 3、实得 5。解析层保留负数，计算层错误地过滤负数。删除过滤后得到 3，单独传 -2 得到 -2，原有正数用例通过。
- 按 Feature 走查同一 CLI 的跨模块 JSON 输出。先固定负数回归，再比较「计算层格式化」与「计算层返回统计、入口负责序列化」两种边界，选择后者保留纯文本输出。入口与统计模块共享一个返回契约，由单个实现者串行调整。新增用例先失败再通过，`--json 5 -2` 返回总数 3 和计数 2，空输入两项为 0，非法参数退出 2。以上为人工执行流程和真实终端结果，没有跑线上模型自主选路、独立代理复核或 PR 发布。
- watch-pr 帮助入口及 54 项测试通过。依赖按锁文件安装到独立缓存。状态图 102 项逻辑与配置测试通过（包括 TLC 对照 4000 组配置），另有 66 项回放通过。真实 Counter 输出 4 个状态、3 条边、退出 0。CounterDeadlock 输出反例、退出 1。原始 CLI 套件中直接执行 TypeScript 替身、Unix 启动器和信号用例在 Windows 失败或阻塞，已为回放指定编译后的替身。没有验收全部 Unix 用例、WSL、Lean 实际证明或 GUI 交互。

## P2 角色注册与配置

Windows，codex-cli 0.178.0，Python 3.11，隔离 CODEX_HOME。按[官方角色配置](https://learn.chatgpt.com/docs/agent-configuration/subagents)和[插件清单](https://developers.openai.com/codex/plugins/build/)核对。以下是这一版 CLI 的观察。

- 在带根清单和兼容清单的本地插件中放入测试角色。普通请求发现了 setup-pstack 和用户目录中的对照角色，没有发现插件的 agents 或 .codex/agents 下的测试角色。采用显式注册，保留 [实现角色](../plugins/pstack/agents/poteto-agent.toml)和[注释角色](../plugins/pstack/agents/comment-sicko.toml) 作为职责来源。
- 从已安装的插件缓存运行 [管理脚本](../plugins/pstack/skills/setup-pstack/scripts/manage_agents.py)。临时 Git 项目未受信任时没有注册到会话，受信任时两个角色均可见。用回环模型分别请求两个角色，子请求各自包含实现角色的首读要求或注释角色的开场白，模型与父请求一致。卸载后目标目录无角色文件。双角色同时派发时有回环测试卡住，原因未确定，P4 复验并发。未验证桌面 GUI 或线上模型的实际执行效果。
- 运行 `python -X utf8 -m unittest discover -s tools/port` 检查作用域、重复安装、升级、冲突、人工修改保护及模型覆盖。模型可用性由调用方根据宿主提供，脚本只校验传入集合。没有写入日常用户配置，也不会自动信任项目。
- 模板不设置模型、推理或速度。工作流只保留两个命名角色，其他分工按任务传递。命令、冲突处理和通用代理回退见 [setup-pstack](../plugins/pstack/skills/setup-pstack/SKILL.md)。

## P1 正式包验收

Windows，codex-cli 0.178.0，独立 CODEX_HOME。以下记录针对 codex 分支的 P1 插件。后面的基线章节记录移植前的实验。

- GitHub 市场以 `--ref codex` 安装，首个验收快照为 `b42dd28`。市场名 `pstack-ports`，插件名 `pstack`。插件内保留便携清单和兼容清单，安装范围仅限 `plugins/pstack/`。技能引用的指南、脚本、`worker.md`、24 条原则和许可证随包。Benny 保留在原相对位置，未启用自动化。
- 本地缓存 701 个文件与源目录逐字节一致，无 Git 元数据、node_modules 或日志。远程安装同为 701 个文件。脚本目录没有 CRLF 或混合换行。本地移除插件后版本缓存消失，市场可移除。临时目录下 CLI 的 PATH 别名警告未影响测试。
- 本地与远程实测 App Server 的 skills/list 均返回 60 个启用技能，零加载错误。用回环模拟提供方检查本地 CLI 请求和远程安装后的 App Server turn/start。普通输入仅发现 pstack:setup-pstack，显式选择 pstack:poteto-mode 才注入正文。未调用线上模型，未在日常桌面配置中安装插件。
- 尚待 GUI 验收市场选择、技能选择器和更新后刷新。角色注册与工作流执行分别在 P2、P3 验证。

### 桌面 App 复验清单（待执行）

记录 App 版本、市场提交和测试前的安装状态。使用独立测试配置，保留原有市场与插件。

- [ ] 在插件页确认市场指向本仓库的 `codex` 分支，检查插件名称、图标与版本，安装后确认已启用。
- [ ] 新建普通对话检查没有自动加载 poteto-mode。另开对话，从技能选择器选择 `$pstack:poteto-mode`，仅询问首条铁律和 `worker.md` 的相对位置，不执行开发任务。对照安装包原文核实。界面行为与上面的请求注入证据分开记录。
- [ ] 从旧版本更新至包含可见变更的提交，检查插件详情和新会话的技能选择器是否刷新、是否重复出现。记录是否需要重启。
- [ ] 卸载测试插件，新会话中确认选择器已移除对应技能，清理本次添加的测试市场。

## 基线和工作树

`main` 维护中文精译、公共工具和这份笔记。`codex` 单独提交适配改动。两者共用远程、标签和对象库，暂存区分开。普通克隆不会重建嵌套工作树。

| 项目 | 值 |
| --- | --- |
| 上游 | cursor/plugins 0.15.51 · aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb |
| 中文来源 | 8981a0b5638d2122e0bfa1d5e5e9d63b08d15130 下的 pstack-zh |
| codex 根提交 | 7575efffeea66f14f78fcb09c07c2675882cb0a4 |
| 相同的 Git 树 | e70f0fc4e6e6af4f38ddfbb72c8419eee018dbe2，共 643 个文件 |

在主仓库执行以下命令检查工作树和适配差异。第一条 diff 应为空。第二条包含后续的所有适配改动。

```sh
git worktree list
git diff --exit-code 8981a0b:pstack-zh 7575eff
git diff --stat 7575eff codex
git -C pstack-codex status -sb
```

已有本地 codex 分支且尚未检出时，用 `git worktree add pstack-codex codex` 挂载。若将来从已发布的远程分支首次创建，用 `git worktree add --track -b codex pstack-codex origin/codex`。备份或清理主目录前单独检查嵌套工作树，避免删除未提交文件。

独立工作树不会沿用主仓库的 Git 属性。Windows 首次检出有 513 个要求 LF 的文件变成 CRLF。第二次提交恢复脚本的 LF 规则，路径前缀随插件根目录调整。移动脚本时要同步检查 `git ls-files --eol`。

## 本地安装实验

Windows，Git 2.56.0，codex-cli 0.178.0。使用临时 Git 仓库和单独的 CODEX_HOME，测试插件仅含一个 example 技能。未安装真实 pstack，未启动模型。临时目录下 CLI 提示无法创建 PATH 别名，以下两条安装命令均成功。

```sh
codex plugin marketplace add <本地工作树路径> --json
codex plugin add psprobe@pslocal --json
```

市场清单位于 `.agents/plugins/marketplace.json`，插件清单位于插件根下的 `.codex-plugin/plugin.json`。更换市场条目的本地 source.path 后，在新的 CODEX_HOME 检查返回的 installedPath，包含隐藏文件。

| source.path | 实测缓存内容 |
| --- | --- |
| `./`，普通仓库 | 插件之外还复制了 .agents 和整个 .git 目录 |
| `./`，关联工作树 | 复制了 .git 文件，gitdir 仍指向原工作树的管理目录 |
| `./plugins/psprobe`，关联工作树 | 只有 .codex-plugin 和 skills |

建议分支根目录放市场清单，插件放在 `plugins/pstack/`，避免把本地 Git 元数据带进缓存。另一种可行方向是从干净的导出目录安装。尚未移动基线文件。CLI 帮助提供 `marketplace add owner/repo --ref codex`，仍需在分支发布后实测远程安装和升级。

## 技能与子代理实测

同一 CLI 版本。每组实验使用独立 CODEX_HOME，模型提供方指向本机回环地址。CLI 未登录，用固定的 Responses 流式事件驱动真实的 CLI 和 app-server，检查发出的请求、工具清单和安装缓存。未调用线上模型。可验证平台交给模型的内容，无法据此判断模型是否主动遵守工作流。

### 技能

1. 复制 codex 工作树的 skills 到临时市场，加入兼容清单 .codex-plugin/plugin.json。对带有 disable-model-invocation 的 59 个技能分别生成 agents/openai.yaml，配置 policy.allow_implicit_invocation 为 false。setup-pstack 保持默认。打包时取干净的受版本控制文件，避免夹带 statechart 下本地安装的 node_modules，长路径在 Windows 复制时可能失败。
2. 安装后调用 app-server 的 skills/list 强制刷新。60 个技能全部启用，零加载错误。首轮技能目录只列出 pstack:setup-pstack。通过 turn/start 传入列表返回的 pstack:poteto-mode 名称与路径，模型请求中出现正文的「铁律」段落。缓存中找到同级 `worker.md` 和相邻的 24 个原则入口。
3. 用两个最小技能对照。普通请求只列出允许隐式调用的技能。codex exec 传入字面量 `$psprobe:example` 注入了隐藏技能正文，`$example` 未注入。文档示例优先使用带插件名的全称，PowerShell 中用单引号避免变量展开。

### 代理

| 测试位置或条件 | 实际发送给模型的 spawn_agent 角色列表 |
| --- | --- |
| CODEX_HOME/agents/zuser.toml | 包含 zuser |
| 项目 .codex/agents/zproject.toml | 受信任时包含，显式不信任时不包含 |
| 插件 agents/zplug.toml、插件 .codex/agents/zinner.toml | 均未出现。兼容清单额外写入 agents 指向 ./agents/ 也未生效 |

用模拟响应请求启动 zuser，指定独立上下文，不传模型和推理档位。CLI 返回子代理 ID，子请求含专属 developer_instructions 和允许隐式调用的插件技能。父子请求均为测试配置的 gpt-5.4 和 high。这里的模型名仅用于测试请求字段。

建议随插件提供两个 TOML 模板，由 setup-pstack 检测并引导注册，处理已有同名配置与升级。暂不假设插件安装自动注册角色。测试只覆盖[官方插件构建指南](https://developers.openai.com/codex/plugins/build/)中的兼容清单，未验证新版根清单、Desktop UI 或远程安装。

## 基线阶段的适配与验收清单

下表保留首次实验时的设想。后续决策和验收以 [Codex 完整适配计划](codex-adaptation-plan.md) 为准。

保留原文、示例、触发规则、验证与停止条件。暂缓按任务分配模型、预算映射及跨厂商调度。只定义 poteto-agent 和 comment-sicko，默认省略模型和推理档位。检查宿主是否有全局覆盖。以下为完整版本的验收范围。

| 范围 | 验收重点 |
| --- | --- |
| 60 个技能 | 59 个显式调用技能设置 agents/openai.yaml 的 policy.allow_implicit_invocation 为 false，保留 setup-pstack 例外。测试普通对话、显式调用和内部文件引用 |
| setup-pstack 和两个代理 | 检验插件能否直接注册角色，必要时测试项目级 .codex/agents。保留本地验证与形式化验证技能引导 |
| poteto-mode | 验证 `worker.md` 首读、完整技能与 24 条原则的按需读取、角色复用条件、结果回收 |
| arena、swarm、interrogate | 实测独立上下文、隔离输出、并发限制和失败回收。异厂商裁判不可用时，单独记录是否改用独立同模型裁判，待定 |
| 22 个 playbooks | 检查 /loop、事件唤醒、交接和退出条件。autopilot-stack 在验证通过后不得自行合并 |
| recall、reflect、automate-me、Benny | 区分本地历史、定时任务和外部连接权限。Benny 继续作为可选组件，避免自动启用 |
| 脚本和指南 | 检查 statechart、worktree-audit.sh、日志路径、命令示例和跨技能链接，分别验证 CLI 与 App |

官方参考包括[技能调用策略](https://learn.chatgpt.com/docs/build-skills)、[代理定义与继承](https://learn.chatgpt.com/docs/agent-configuration/subagents)和[自动化运行环境](https://learn.chatgpt.com/docs/automations?surface=app)。文档描述不代表本机已经通过验收。
