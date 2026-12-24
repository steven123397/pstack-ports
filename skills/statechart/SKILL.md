---
name: statechart
description: "Check a TLA+ model with TLC or a Lean 4 proof and draw it as Mermaid. Report shortest bug paths for TLA+, and plain-English lemma graphs, proof trees, gaps, failing steps, native code, and custom axioms for Lean 4. Use for /skill:statechart."
disable-model-invocation: true
---

# Statechart

用操作者的日常语言，画出 TLA+ 系统的状态流转过程，或 Lean 4 证明的推导结构。

## 运行方式

从 `omp skill list --json` 中取 `statechart` 的 `baseDir` 作为 `skill_dir`。`skill://statechart` 用于读取说明，不是可执行文件路径。第一个位置参数决定进入 TLA+ 还是 Lean 4 模式。两种模式下，`--out DIR` 都必须是新目录或空目录。

下文命令使用 OMP 的 Bash 工具。POSIX 下用 `sh "$skill_dir/scripts/statechart"` 启动，脚本会自动选择 Node 22.18 至 22.x、Node 23.6 及以上、Bun 1.1.5 及以上或 Deno 2.0 及以上。在原生 Windows 下，将这个前缀换成 `node --disable-warning=ExperimentalWarning "$skill_dir/scripts/statechart.ts"`，Node 版本要求相同。

### TLA+ 模型

在仓库目录之外的临时文件夹里干活，写好 TLA+ 规约和配置文件，然后运行：

```sh
sh "$skill_dir/scripts/statechart" SPEC.tla [--config FILE] [--view FILE] [--out DIR]
```

已有工具链时，将 `TLA2TOOLS` 设为 `tla2tools.jar` 的绝对路径，`JAVA` 指向 Java 11 及以上版本的可执行文件（默认使用 `PATH` 中的 `java`）。未设置 `TLA2TOOLS` 时通过 mise 查找 TLC 和 Java，首次安装需要联网。`--tactics` 仅适用于 `.lean` 文件，传给 `.tla` 输入会以退出码 2 退出。

### Lean 4 证明

针对锁定到 Lean `v4.34.1` 的 `.lean` 文件，或不带 `lean-toolchain` 的独立 `.lean` 文件运行：

```sh
sh "$skill_dir/scripts/statechart" FILE.lean THEOREM [--view FILE] [--tactics] [--out DIR]
```

- `THEOREM` 接受完整声明名，或 `FILE.lean` 中唯一的点分后缀名。unsafe 声明和非定理定义会以退出码 2 退出。
- 把 `--out` 指向仓库之外的临时文件夹，避免把图表留在工作区里。不传 `--out` 时，输出默认写到 `FILE.lean` 同级的 `<short-theorem>-proof` 目录。
- `--view FILE` 将直白易懂的视图模块套用到 `lemmas.mmd` 和 `proof.mmd`。
- `--tactics` 在 `proof.mmd` 的节点框内展示原始 Lean tactic 语句。
- `--config` 仅适用于 TLA+ 规约，传给 `.lean` 输入会以退出码 2 退出。
- 工具链查找顺序依次为 `LEAN_SYSROOT`、从包根目录查找 `PATH` 中的 `lean` 和 `lake`，最后通过 `mise` 的 `http:lean` 安装锁定版本 `v4.34.1`。每个解析出的可执行文件都必须报告 `v4.34.1`，其他任何锁定或版本均以退出码 2 退出。
- 在 Lake 包上运行会原地调用 `lake setup-file`。`lake setup-file` 会写入已 gitignore 的 `.lake/` 目录，且在包缺少清单时可能生成 `lake-manifest.json`。请先把 Lake 包复制到临时文件夹再运行，别把 `.lake/` 留在工作区里。

## TLA+ 工作流

### 编写规约

- 把操作者认可的每一条业务规则写成一条 `INVARIANT`。规则可以约束页面显示、返回结果、落盘值或发出的消息。补上规则所需的任何变量，绝不要为了凑通过去削弱规则。
- 把 `Next` 写成各个动作的析取，例如 `YouPressPlay \/ YouPressStop`。不这么写的话，TLC 会把每一步都统一叫成 `Next`。
- 没有任何出边的状态会触发 `NoDeadlock` 违规，哪怕它是一个合法终态。如果规约里已有 `INVARIANT` 或 `PROPERTY` 占用了 `NoDeadlock`，死锁规则改名为 `CHECK_DEADLOCK`。往 `Next` 里补一个无副作用的终态动作，比如 `Done == phase \in {"paid", "failed"} /\ UNCHANGED vars`，并在 `step()` 里给它配个标签。

### 设计 TLA+ 视图与状态图

把操作者能看懂的状态标签、箭头标签、阶段、配色和标题写进 `--view FILE` 模块。它导出的 `state(vars)` 决定了状态图的形态：

- 返回字符串，画扁平状态图：`export const state = (v) => (v.paid ? "Paid" : "Paying");`
- 返回数组，画带父状态的嵌套图：`export const state = (v) => v.main.split(".");`
- 返回对象，每个键画一个并行区域（parallel region）：`export const state = (v) => ({ Playback: v.playback, Volume: v.volume });`

状态标签只写操作者看得到或关心的事，比如「Paying」或「Lease held, write pending」，别把模型变量名塞进标签。在 `vars` 里，TLA+ 序列（sequence）是从 1 开始编键的对象，所以 `v.pc[1]` 对应 `pc[1]`；集合（set）则是数组。

导出 `step(action, from, to)`，根据 TLC 动作名以及这一步前后的 `vars` 给箭头加标签。按操作者眼里的变化来写，比如「you press play」或「the connect fails」，不要出现代码或 TLA+ 动作名。两个动作在图上产生相同状态转移时，给它们同一个标签以合并成一条箭头。

某一步有触发前提时，在标签末尾用方括号按操作者的语言写明条件，比如 `you press play [while the file loads]`。在并行区域图（regions chart）里不要手动为其他区域写方括号。脚本会自动加上其他区域的条件（例如 `[when Offline]`），手写方括号会把它覆盖掉。如果某个未标注的内部值决定了目标状态，直接把结果写进标签，比如「the roster read fails」。

视图模块还可以导出以下三个可选属性：

- `group(vars)` 返回阶段名。合并到同一个图状态底下的模型状态若属于不同分组，该图状态就不着色。
- `colors` 将每个分组名映射到 `blue`、`orange`、`purple`、`yellow`、`teal`、`tan` 或 `pink`。
- `title` 设置图表顶部标题。

让 `state()`、`group()` 和 `step()` 只依赖各自入参。脚本对每个模型状态最多调一次 `state()` 和 `group()`，对每一步最多调一次 `step()`，图表和 `report.md` 复用同一份结果。

停留在同一个状态标签内的自环步骤不会被画出来。如果操作者必须看到这一步，就把状态标签拆细。

尽量把总箭头数压在 20 条以内。第一步先放粗 `state()` 标签颗粒度。把行为一致的值合并，去掉操作者不需要关心的细节（比如返回后什么也不改的在途请求）。保留每条 bug 路径上的每个状态和每个标记。绝不要把 `breaks` 状态稀释成 `mayBreak`，也不要把违背不同规则的状态合并在一起。如果图还是太密，在 `step()` 里对不需要的步骤返回 `null`（比如全局重置或重复箭头）。隐藏步骤时必须遵守四条规则：

- 保证图上每个状态依然能从起始状态沿箭头到达。
- 凡是模型里能继续走的图状态，图上至少保留一条出边。
- 要么把某条箭头对应的全部步骤一起隐藏，要么一个都不藏，避免悄悄收窄箭头条件。
- 在交接说明里列出被隐藏的步骤。

### 读懂 TLA+ 报告

- 图上某状态底下的全部模型状态都违背规则时打 `breaks` 类，仅一部分违背时打 `mayBreak` 类。图例（Legend）按标记列出违规规则，并把多条违规合并到同一个标记上，所以交接时要说清哪个状态破了哪条规则。在并行区域图里，只要包含某状态的每一种区域组合都可能违背规则，该状态就会被打标；如果某组合可能违背规则但其中没有一个子状态单独打标，那么该组合里的每个状态都会被打标。
- TLC 碰到违规状态后仍会继续探索，因此图里会包含 bug 之后的状态，且无界模型可能永远跑不完。请把常量定小，或者加上 `CONSTRAINT`。
- 使用 `VIEW` 或 `SYMMETRY` 时，TLC 会把等价状态折叠成一个代表状态。箭头可能指向这个代表状态而不是步骤实际抵达的状态，`report.md` 会注明这种情况。
- TLC 会检查跨过 `CONSTRAINT` 或 `ACTION_CONSTRAINT` 之后抵达的状态是否违背规则，但不会继续探索它，也不会检查它的死锁。只有当某条最短 bug 路径停在这个越界状态上时，图里才会画出它，并由 `report.md` 给出路径。TLC 同样会检查被 `ACTION_CONSTRAINT` 排除的步骤执行后的规则状态（哪怕另有路径能到达下一状态）；只有当最短 bug 路径以该步骤收尾时，图里才会画出这一步。
- 脚本先按原样配置用单 worker 跑 TLC。每查出一条违规规则，就把它移出配置重跑 TLC，直到没有规则违背为止。第一条违规之后的每次重跑会在 100,000 个独立状态处封顶停机。如果某次重跑触顶或报错中止，`report.md` 会在「Rules not checked」下把跳过的规则列出来，图上也不会打标。这些规则可能成立也可能违背。把已违规的规则从配置里移除，或者缩小模型规模即可检查它们。由于封顶模块会改变 TLC 的变量顺序，`PROPERTY` 重跑可能返回不同的反例。
- `tlc.out` 保存原样配置下 TLC 的原始输出。当图上省去了某条违规规则的 bug 路径时，`tlc-RULE.out` 保存找到它的那轮运行输出。当 Java 带 `-XX:+UseParallelGC` 运行且 TLC 重复打印第一条警告时，`tlc.out` 只记一次，因为 TLC 在 `-tool` 输出里会省掉重复副本。

## Lean 4 工作流

单次运行会对 `FILE.lean` 做一遍完整求值与类型检查（elaborate），并向 `--out` 写入最多四个文件：

- `lemmas.mmd` 画出定理依赖关系 `flowchart TD`，上限 60 个节点。每个引理先展示按词或分句边界截断的文档注释摘要，下方附短名，图例注明 `Arrows mean uses`。实线边只跨越编译器辅助声明；虚线 `via def` 边跨越用户自定义定义、opaque 声明或归纳类型；粗边标出最短未证路径。
- `proof.mmd` 在定理包含 tactic 步骤时画出证明树 `flowchart TD`，上限 40 个块。节点框省略类型和绑定器前缀，并去掉嵌套分叉里重复的父前缀（如 `mp.`），同时把标准 Lean 分支标签 `mp`、`mpr`、`inl`、`inr`、`zero`、`succ`、`nil`、`cons`、`true` 和 `false` 译成直白表达。不传 `--tactics` 时，节点框隐藏原始 tactic 脚本，只显示命题目标、新增局部假设、调用的引理以及结果状态（`Proven`、`Unproven gap (sorry)`、`Failing step`、`Open goal` 或 `Depends on unproven gap`）。
- `report.md` 列出审计判定结论、最短未证路径、完整公理清单、每个证明块未截断的假设/目标/tactic 脚本、引理陈述以及限定在目标定理范围内的 Lean 诊断信息。
- `facts.json` 保存 `scripts/lean/Extract.lean` 产出的 `format: 1` JSON 数据。

### 编写 Lean 4 视图

在 `--view FILE` 模块中提供直白易懂的标题、命题摘要、分组名和分支说明：

- `title` 为字符串或 `{ lemmas?: string, proof?: string }`。
- `lemma(info)` 返回直白字符串、`{ label, group?, hide? }`、`null`（用于隐藏无问题的支撑引理）或 `undefined`。
- `group(info)` 返回替代原始模块名的直白子图标题、`null` 或 `undefined`。
- `branch(info)` 为证明树节点返回直白字符串或 `{ label, detail? }`。`info` 携带稳定 `id`（如 `"root"` 和 `"root.0"`）以及 `goal`、`newHyps`、`tactics`、`lemmas`、`status`、`caseTag`、`rawCaseTag`、`depth`、`isRoot`、`isLeaf` 和 `times`。当 `times > 1` 折叠了目标不同的多个分支时，`info.goal` 为 `""` 且 `info.newHyps` 为空。
- `caseLabel(tag, info)` 为分叉分支返回直白边标签，或返回 `undefined`。

编译器强制执行三条可靠性（soundness）规则：

- 视图绝不能隐藏目标定理、任何包含 `sorry` 或失败步骤的节点、任何自定义公理、任何原生计算节点，或任何依赖未证缺口或公理的引理。一旦视图试图隐藏其中之一，命令直接以退出码 2 退出。
- 视图绝不能篡改信任分类，也不能把未证分支涂绿。状态类名、红/琥珀色图形、粗边以及信任徽章一律直接来自 Lean 事实数据。
- 当视图隐藏一个无问题的支撑引理时，编译器会自动桥接跨过它的传递依赖边，保留全部公理以确保 `checkAxioms` 仍与 `Lean.collectAxioms` 一致，并在图例和 `report.md` 中记下被隐藏的数量。

### 退出码与信任边界

- 退出码 `0` 表示证明闭合，且最多只用到了 `propext`、`Classical.choice` 和 `Quot.sound`。
- 退出码 `1` 表示存在审计问题，包括 `sorry`、目标定理中的失败步骤、未关闭的目标（open goal）、未经检查的原生代码（如 `native_decide` 或 `Lean.ofReduceBool`），或自定义公理。
- 退出码 `2` 表示参数无效、`--view` 导出非法或违反可靠性规则、不支持的 Lean 版本锁定、带 `module` 头的文件、定理缺失或有歧义，或者 `checkAxioms` / `checkTree` 不变量检查失败。
- 退出码 `130` 或 `143` 表示 `SIGINT` 或 `SIGTERM` 中止了运行、杀掉了工作进程组且未写入任何文件。

tactic 提取会原地 elaborate 包代码，因此 Lean 图表只用于解释证明结构，不能替代独立的构建或公理校验门禁。

## 展示图表

TLA+ 用 `mermaid` 代码块展示 `chart.mmd`；Lean 4 先展示 `lemmas.mmd`，再视情况附上 `proof.mmd` 供下钻查看。

对于 TLA+，图表预算上限是原样配置下 TLC 算出的 500 个状态。超过 500 个状态时，命令只画 bug 路径；如果一条规则都没破，就不生成 `chart.mmd`。它依然会检查每条规则，`report.md` 会给出总状态数和每条 bug 路径。想看全图就把模型规模缩小。

当操作者要图片，或者图太大不适合直接看文本时，用 `read` 读取 `skill://statechart/references/render.md`，按其中的说明用 Pele 渲染图表。除非操作者明确要求，不要换其他渲染器。

## 交接汇报

把每张图表、对应的 Mermaid 源码，以及重新生成到新 `--out` 目录的命令一并交给操作者。

- 对 TLA+，每个 bug 补一行说明，写明规则名、操作者语言下的规则含义，以及 `report.md` 里带编号的路径。老实交代模型省略了什么，以及 `--view` 隐藏了哪些步骤。
- 对 Lean 4，以直白易懂的引理依赖图 `lemmas.mmd` 打头，附上 `proof.mmd` 作为可选下钻视图。列出 `report.md` 中的每条未证路径和退出判定结论，并注明 `--view` 隐藏了哪些支撑引理。

如果 TLA+ 模型描述的是真实代码，把每一条 bug 路径对着真实代码一步步重放成测试或现场复现，一个动作对应一步操作。如果真实代码里没复现出这个 bug，先假定是模型写错了，直到你能证明模型没错为止。
