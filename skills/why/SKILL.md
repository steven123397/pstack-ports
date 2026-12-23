---
name: why
description: "Use for 'why does X work this way', 'why we picked Y', design rationale, regressions, postmortems, or data-backed thresholds. Returns a cited read on decisions and tradeoffs. Use how for runtime behavior."
disable-model-invocation: true
---

# Why

从历史记录里找答案，别光盯着当前代码猜。去读引入目标代码的那批 commit 和 PR 讨论，以及后续每一次修改记录；如果线索太薄，再追查其他资料来源。原话引用作者当时写的理由，把你自己的推测明确标成推断，并如实指出记录里查不到的空白之处。
