---
name: principle-attack-the-premise
description: "Apply when two or more fixes that share one premise have failed the same gate. Write the premise down and test it directly before you write another fix that assumes it."
disable-model-invocation: true
---

# Attack the Premise

当基于同一个前提的两次及以上修复都在同一道关口失败时，该怀疑的是那个前提，而不是修复写法。

- 把这个前提写下来，也就是每次失败的修复都默认成立的那一句话。
- 动手写下一次修复前先验证它。找一个「如果前提为假，结果就会不同」的观察项并亲自实测。既看误差有多大，也看失败样本是怎么分布的。
- 如果证据推翻了前提，找出这些失败案例身上共同具备、但原前提没预测到的特征。如果某一部分总是落在吃亏的那一侧，去改把它推到那里的原因，别再套一层机制替它善后。

前提还没写清楚并验证过之前，不要动手写下一次修复。
