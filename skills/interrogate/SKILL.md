---
name: interrogate
description: "Use for \"interrogate\", \"adversarial review\", \"multi-model review\", \"challenge this\", \"stress test this code\", \"find blind spots\", or \"tear this apart\". Adversaries try to break a change or design, and only findings proven by a run survive."
disable-model-invocation: true
---

# Interrogate

让对抗评审代理专门去把改动或设计跑崩。查出的问题（`finding`）只有靠真实运行证出来才作数。只汇报查出的问题，不要动手改代码。

## 定框

范围按用户点名的为准；没点名时，默认取当前分支从与基线分支的 merge base 到当前工作区的完整 diff。先读 `skill://in-your-own-words`，根据用户消息、commit 历史和 PR 描述把改动意图复述清楚。意图模糊就直接问用户。

## 并行扇出

读 `skill://arena`，只复用 Phase A 第 3、4 步与 Phase B 的并行隔离方式，做四处调整：

1. 模型列表读 `interrogate reviewers` 行而不是 `arena runners` 行，缺行用 `skill://poteto-mode:raw` 的 Subagents 同名默认列表。
2. 从当前工作区隔离，不指定 `--rev`。对照父工作区核对范围内已暂存、未暂存和非忽略的未跟踪文件，不能只取 HEAD。缺少必需输入的席位不能报通过。
3. 主对话在 `eval` 工具的同一单元内并发派通用工人，省略 `agent`，每席 `isolated=True, apply=False, merge=False`，整组收齐终态，保留各自的复现补丁。经 `poteto-mode` 进入时遵守工人首行规则。
4. 不发评分标准，不要候选方案或设计缘由。给每席相同的范围、意图和以下 `brief`：

> 想办法把这次改动跑崩。每一条查出的问题，都必须拿对着真实代码跑出来的证据证明，比如一条挂掉的测试、一个复现脚本，或者直接显示错误行为的命令输出。面对设计稿或计划书，就跑一个原型或在当前代码树里实测探查。复现脚本留在你自己的 `worktree` 里。每条问题必须写清标题、确切命令、实际打印的输出，以及原定意图要求的正确输出。没实际跑过的东西一律别报，包括代码风格、命名、结构偏好，以及得等以后再改代码才会出事的假设性风险。一条没查出来也是完全合法的结果。

## 复核验证

按 `skill://arena` Phase F，由主对话逐条检查命令与复现脚本，在未改动的同一基线上亲自复跑。需要恢复脚本时，从当前工作区用 `ovnfs new --name <唯一名称>` 建独立副本，只还原该席的复现材料，不带入对被测代码的修改，结束后用 `ovnfs rm <名称>` 丢弃副本。不能安全重跑或缺少证据的项标明原因，不算已证实。只有当输出确实暴露了故障、且该故障确实违背了原定意图时，才保留这条 `finding`；其余全部剔除。共享同一个根因的问题合并成一条。

跳过 `arena` 的 Phase C、D、E。不同对抗评审代理能抓出不同的真实故障，所以最终结论要汇总保留每一条经实跑复核成立的 `finding`，而不是只选某一个代理的清单。

## 输出格式

- **意图（Intent）：** 前面复述的改动意图。
- **查出的问题（Findings）：** 列出每一条复核通过的 `finding`，附确切命令、实际输出、它如何违背了原定意图，以及是哪几位对抗评审代理查出来的。如果全军覆没一条都没留下来，直接写「无经实证成立的问题」。
- **已剔除项（Dropped）：** 按对抗评审代理分别列出被剔除的条数及剔除原因。缺席、阻塞和未覆盖范围单列，不能把没跑成说成没问题。
