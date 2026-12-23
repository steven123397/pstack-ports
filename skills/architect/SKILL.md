---
name: architect
description: "Sketch types, signatures, and module structure before code, then stay in the loop while implementation fills in. Use for /architect, 'architect this', 'design this', or non-trivial work where jumping to code would lock in the wrong shape."
disable-model-invocation: true
---

# Architect

动手写代码之前，先顺着代码把改动触及的每一个系统追一遍，再勾勒出两种不同的形态方案（类型、函数签名、模块边界），挑出满足以下三个条件的那一种：每份状态只有唯一归属者、每项任务只有一种做法、调用方需要知道的细节最少。如果变通补丁一再重复出现，直接重新设计，不要继续打补丁。

体量庞大或存在争议的设计，由主对话读取并执行 `skill://arena`，不要独自画草图拍板。
