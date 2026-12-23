---
name: principle-prove-it-works
description: "Apply after completing a task, before declaring done. Verify against the real artifact (run the feature, read the actual value, inspect the diff), not a proxy, self-report, or 'it compiles.'"
disable-model-invocation: true
---

# Prove It Works

每项产出都必须直接检查真实产物本身，包括实跑功能、读取实际结果、核查 `diff`。表面替代指标（文件修改时间、口头自报、缓存输出、「能编译」）一律不算数。检查失败时，先怀疑观测手段有没有问题，再下结论说系统坏了。

能脚本化的检查就写成脚本。一个可重复执行的确定性比对脚本，远胜过肉眼临时扫一眼。把脚本输出放在人类看得见的地方；只有事后需要留存审计轨迹时，才把脚本提交进仓库。
