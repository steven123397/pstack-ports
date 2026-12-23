---
name: principle-foundational-thinking
description: "Apply before writing logic: choosing core types and data structures, sequencing scaffold-vs-feature work, asking what concurrent actors share. Get the data structures right so downstream code becomes obvious."
disable-model-invocation: true
---

# Foundational Thinking

动手写逻辑前先把数据形状定对。尽早定义核心类型，把每种访问模式顺一遍，挑出契合主路径的数据结构。消除结构层面的重复，而不是机械消灭每一行相似代码。

在多个执行体之间共享任何状态前，先问如果另一个执行体并发改了它会发生什么。只要答案不是「什么都不会发生」，就拆开隔离。

先搭脚手架。凡是能帮到后面每一个阶段的基建（CI、测试、共享类型），都在清理完死代码之后优先落地。保持每个 commit 小而单一。
