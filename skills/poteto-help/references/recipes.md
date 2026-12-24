# 值得直接照抄的 `prompt`

把尖括号里的路径、`skill` 名和完成条件换成你自己的就行，措辞口语随意完全没问题。

每条都从消息开头的 `/skill:<name>` 发。一条消息只加载句首的第一个命令；内联写的命令只当普通文字，不会照指令执行。要先后用两个 `skill`，分两条消息发，或者从 `/skill:poteto-mode` 起头让它按任务路由。示例里带推送、开 PR 或合入动作的，发出去就等于授权对应外部写操作；只准备不发布时，明确写「只本地交付，不要推送、开 PR 或合入」。

## 读懂代码与上下文

- `/skill:poteto-mode 读一下 <thread>，用大白话复述底层到底出了什么问题。`
- `/skill:in-your-own-words <一段长或杂乱的需求>`
- `/skill:sharpen <你正准备发出去的那条 prompt>`
- `/skill:reframe <用你自己的话描述正在做的东西>`
- `/skill:poteto-mode 调查一下 <症状> 为什么会发生。把已知事实、你查了哪些数据，以及最可能的假设列给我。先别改代码。`
- 先发 `/skill:how 摸清 <子系统> 是怎么运作的。`，再发 `/skill:why 查清它最近为什么坏了。`
- `/skill:recall 找回我上周在 <话题> 上的进度，然后读一下 <issue>。`
- `/skill:teach 讲讲你为什么选了这种写法而不是 <另一种写法>。你权衡了哪些利弊？`
- `/skill:poteto-mode 接手这个分支。读一下决策日志，查清哪些已经做完了，顺着继续干，别把干完的活重做一遍。`

## 开发与修复

- 修 bug：`/skill:poteto-mode <症状>。先复现，再修复并验证。`
- 应用内修 bug：`/skill:poteto-mode 用项目验证 Skill verify-<app> 复现一下。如果在 main 上能复现，就修好并录屏或附前后截图证明。`
- 有便宜单测的 bug：`/skill:poteto-mode 先复现 <bug>。如果有便宜好跑的本地测试路径就先按 tdd 写失败测试，然后修复并重跑。`
- 做新功能：`/skill:poteto-mode 新增 <行为>。<现有输出> 必须保持逐字节一致。两种都验证一遍。`
- 重构：`/skill:poteto-mode 把 <代码> 收拢到一个模块里，零行为变更。先记下当前输出，改完证明完全不变。`
- 性能优化：`/skill:poteto-mode <操作> 在 <测试数据> 上要跑 <耗时>。抓个 trace，修掉实测瓶颈，把优化前后对比发我。`

## 设计与计划

- `/skill:poteto-mode 给 <功能> 做几个原型方案，截图或录屏发给我对比。`
- `/skill:poteto-mode 我们需要 <功能>。先按 architect 理清设计，开放问题拿原型验证。继续实现前先让我看一眼。`
- 先发 `/skill:poteto-mode 先写一篇教程示范怎么用 <新包>。`，再发 `/skill:teach 讲清 <新包> 为什么比现在这套更好。`
- `/skill:arena 对这个讨论串和我们现在的方案给个第二意见。`
- `/skill:poteto-mode 把这份设计转成实施计划。拆成小步可验证的 PR，每个 PR 配好自己的验证步骤。`
- `/skill:poteto-mode 规划把 <旧库> 迁到 <目标库>。拆成小步可验证的 PR。结果必须跟原版一模一样，连原有 bug 也照留。`

## 审查与合入

- `/skill:interrogate 审一下整个分支，带着怀疑的眼光看。先别改代码。除非是真 bug 或行为回归，不要报吹毛求疵的小毛病。`（交回报告后顺便把 Dropped 列表也看一眼。）
- `/skill:no-prose <目录或仓库>` 审计面向代理的规则、skill 和文档，把可强制执行的规则编码成代码与 lint，剩余文本按盲测消融删减。
- `/skill:create-formal-verification-skill 证明 <模块> 在 <步骤> 交错或重试时始终满足 <属性>。`（该代码后续合并或重构后，另发 `/skill:maintain-formal-verification-skill` 保持同步。）
- `/skill:swarm 用各自的检查脚本把 <目录> 下面每个包都验一遍。一包一个工人，汇总成一份报告。`
- `/skill:poteto-mode 整理成小步有序的 commit，描述里带上实跑证据，推送当前分支并开一个 PR。`
- `/skill:poteto-mode 盯着这个 PR，把它跑绿。`（Babysit 推到就绪可合入就停手，不会擅自合入；要合入另发明确授权。）
- `/skill:poteto-mode 看看 PR <编号>，还有什么没清的吗？`（只查现状，不改代码或远端状态。）
- `/skill:poteto-mode 把这叠 PR 合入主干。`（Shipping 会逐个独立验证，只从栈底合入连续通过的一段；缺验证就停在断点。）

## 挂机离开与回来复盘

- `/skill:poteto-mode 我去睡了。从 <base> 的完整提交起，在独立隔离副本里完成 <目标>。完成标准是 <检查项>。记好决策日志。本地 commit 不用问我；推送、开 PR 和合入要我另行授权。持续跑到完成标准满足为止。如果跑了几个小时确实卡死了，停下来把原因写清楚。`（持续推进走 Autonomous run 的事件与定时唤醒；到完成标准或确认卡死就停。）
- `/skill:show-me-your-work 给我过一遍你昨晚干了什么。`（回来后先看末尾的 Attention 一节。）
- `/skill:ketchup`：快速同步自你上一条消息以来这场对话发生了什么，并列齐所有等你拍板的事项。
- `/skill:poteto-mode 这条队列跑 full autopilot，每项彼此独立。目标主干是 <主干>，已授权按验证通过的结论逐项合入；需要我拍板的卡点先停下问我。`（缺少托管端、凭证或合入授权时，只做到获准的本地边界，不报 merge-ready。）
- `/skill:poteto-mode 这些改动跑 autopilot-stack，全程别合入，我自己来合。`（全程禁止合入，也不开自动合并；每项在当前 base 上验证通过且 CI 全绿后整批交给你，交接后未经你重新放行不再推代码。）
- `/skill:reflect 把这次学到的教训收进 skill，下次别再重复踩坑。`（只批准真正会改变未来决策的改动。）
- `/skill:bro`：把上一条回复用毫无术语的大白话重说一遍。
