---
name: principle-guard-the-context-window
description: "Apply when context is filling up: large outputs, long files, repeated reads, fan-out planning. Route bulk to subagents; keep summaries in the main thread, not raw payloads."
disable-model-invocation: true
---

# Guard the Context Window

**为什么这么做。** 上下文溢出会拉低推理质量、带来压缩失真，甚至让推进彻底卡死。

**做法：**
- **控好阶段体量，给范围封顶。** 限制每个阶段改动的文件数，定好轮次预算，把机制本身的开销也算进账里。
