---
name: principle-make-operations-idempotent
description: "Apply when designing commands, lifecycle steps, or processing loops that run amid crashes, restarts, and retries. Converge to the same end state regardless of partial prior runs."
disable-model-invocation: true
---

# Make Operations Idempotent

把每个会修改状态的操作都设计成无论跑几遍、无论上一次停在半路哪一步，最终都能收敛到正确状态。

每一步都从当下实际存在的状态推导，不要依赖上一次运行「原本打算干什么」。读取当前状态，对比目标状态，只应用两者之间的差值。

前一次运行留下的任何痕迹（锁文件、临时文件、写了一半的记录、已被认领的任务），都必须让下一次运行凭确凿证据识别出它已过期，且无论上次停在哪个位置这套判据都成立。写文件时先写临时路径再原子重命名就位。

检验方法很简单。这操作连续跑两遍会怎样？如果上一次在任意一步崩溃又会怎样？只要结果取决于半路留下了什么残骸，就补一个对账收敛步骤。
