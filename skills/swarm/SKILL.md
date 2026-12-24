---
name: swarm
description: "Fan out N parallel workers, drain them, and return one report. Use for /swarm, 'swarm this', or parallel coverage, races, gauntlets, and exploration."
disable-model-invocation: true
---

# Swarm

## 开工起手式

派发任何工人前，先用 `todo` 建立或追加以下四项，每个阶段占一项。由主对话统一派发和收齐结果，不让工人再派下一层。

1. 定框（Frame）
2. 并行扇出（Fan out）
3. 汇总收敛（Aggregate）
4. 出报告（Report）

## Phase A：定框

1. 明确说出完成判定条件，以及这批工人最终要交回什么产物或报告。
2. 选定编排形态：按分片切块覆盖、让 N 个工人拿完全相同的 `brief` 赛马，或者两者混用。凡是涉及赛马或混合形态，开派前先声明胜出规则是 `first pass`、`rank all` 还是 `best-of`。
3. 读 `skill://poteto-mode:raw` 的 Subagents 一节，按 `/skill:setup-pstack` 常驻规则的 `swarm workers` 行选模型，缺行默认 `bailian/deepseek-v4.1-flash-1214:high`。按该节解析别名和档位，传精确 `model`，不叠加 `effort`。多模型赛马按分支指定优先，提前写明每一路的模型。预检时区分模型授权和角色档位，`@smol` 显示 `low` 不排除同一已授权模型支持 `high`。若有疑问，查 `omp models --json` 的 `thinking` 和当前会话的限档，不要仅凭角色档位判缺席。选择器被拒就停该席并报 `BLOCKED`，可提出默认值、同家族最近合法档位，不擅自替换。
4. 需要写文件的工人，每人分配独占的可写输出位置。如果工人负责验证或压测特定 commit，每份 `brief` 都必须点名确切的 SHA；涉及性能测量的 `brief` 还要写清测量方法（采样次数、单次样本定义、交替顺序），并要求工人在结果里把 SHA 和方法原样记下来。

## Phase B：并行扇出

从 `poteto-mode` 路由过来时，每席 `task` 或 `eval` 工具的 `agent()` 提示的第一行都要写 `Read skill://poteto-mode/worker.md before anything else.`。一次性并发派发全部 N 个工人，通用工人省略 `agent`。两种派发方式：

- `task` 批量：一条调用 `{ context, wake: "all", tasks: [...] }`，每席 `{ name, task, solutionSpace, model }`，`model` 传第 3 步的精确选择器，`solutionSpace` 写该席问题的开放程度。适合只读探索、验证等不改父工作区的活。
- `eval` 工具的 `agent()`：需要并行隔离且不自动回写时用这种。每席显式设 `isolated=True, apply=False, merge=False`，保留返回的补丁供主对话审阅，不回写父工作区。普通 `task` 只传 `isolated: true` 会按 `task.isolation.apply` 自动回写，不能拿来冒充不回写。

```python
handles = [agent(brief, label=name, model=selector,
                 isolated=True, apply=False, merge=False)
           for name, brief, selector in seats]
results = await wait(handles, raise_errors=False)
```

Python 的 `agent()` 立即返回句柄，不要在派发处 `await` 句柄本身，否则变成串行。JS 等价：每席 `const h = await agent(brief, { label, model, isolated: true, apply: false, merge: false })` 拿到句柄，整组等待用 `await wait(handles, { raiseErrors: false })`。

OMP 原生派发都在本机执行，没有云端环境参数。需要真实云端算力、远端环境或跨机器存续的 brief，只有已接入的远端执行器（扩展 `ctx.startAgent` 注册的代理）能承担；未接入就明说该需求不可用，不拿本地隔离冒充云端，也不判通过。工人需要访问用户本机资源时，本地执行即可。

指定提交的本机验证按 `skill://poteto-mode:raw` 的「指定版本的本地隔离」执行，优先用上面的 `agent()`，即使验证只读也要确保版本隔离。要求从已推送的非默认分支起步时，先核对远程分支指向，在 `brief` 里点名分支和完整 SHA。远端执行器按其接口传起点分支。无法取得指定版本就报阻塞，不能用默认分支或本机脏工作区顶替。

每一份 `brief` 都要自成一体、不依赖外部上下文，包含目标、范围、确切的分片或赛马分支、验证方式，以及汇报格式。汇报状态统一用 `PASS`、`ISSUES` 或 `BLOCKED`，并附证据。能实证缺陷的工人必须报 `ISSUES`，而且要把自己能证明的所有问题全列出来，绝不只报第一个。

如果某个工人掉线或无结果返回，用剩下的 N-1 份继续推进，并记下缺席情况。

## Phase C：汇总收敛

按原始席位 ID 收齐全部终态结果再逐项检查。`wake: "all"` 只是合并通知，一次 `wait` 或 `Completed` 计数都不代表全部成功，计数还包含失败席位。`eval` 工具的整组等待 `wait(handles, raise_errors=False)` 按输入顺序返回，失败席位是错误对象，逐个判断。

按席核对实际模型、档位和证据。凡 `brief` 要求的 SHA 或测量方法缺失、不符，丢弃该结果，用同一份 `brief` 派一名新工人重做一次。第二次仍不合格就记覆盖缺口（gap），不能由主对话补填。覆盖类任务每个必测分片都要有有效结果；缺席、阻塞、缺口都不算通过。

赛马严格执行事先声明的胜出规则。`first pass` 取最先通过验收的有效结果，按实际完成事件而非列表顺序判定，仍须收齐其他席位；顺序不可证就说明无法判先。`rank all` 给出全体排名，`best-of` 按声明的标准选优。绝不要把工人的原始大段输出直接粘贴进报告。

## Phase D：出报告

在对话里交回一份汇总整理后的完整报告，包含结果总表、逐条问题一句话摘要、覆盖缺口或掉线记录，以及用到了赛马时的胜出规则。
