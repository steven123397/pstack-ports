---
name: principle-boundary-discipline
description: "Apply when wiring validation, error handling, or framework adapters. Concentrate guards at system boundaries (CLI, config, network, external APIs); trust internal types and keep business logic in pure functions."
disable-model-invocation: true
---

# Boundary Discipline

校验、类型收窄和错误处理集中在数据跨越系统边界的地方（CLI 参数、配置文件、外部 API、网络）。进入内部之后无条件信任类型，不再重复校验，也不再写多余的判空检查。在边界处把原始数据解析成领域类型，别把传输层或框架类型漏到对外接口面上。业务逻辑放进不依赖框架的纯函数里，外层调用壳尽量做薄。

用两个问题检验。这份数据此刻正在跨越系统边界吗？不是的话，这里的校验就是多余的。这段逻辑能拆成外层壳直接调用的纯函数吗？能的话，抽出来。
