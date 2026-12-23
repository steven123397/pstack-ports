---
name: deslop
description: Remove AI-generated code slop and clean up code style
disable-model-invocation: true
---

# Remove AI code slop

对照 `main` 检查当前分支的 diff，清理本分支引入的 AI 生成代码冗余。提交前也要检查本次待提交的改动，不碰无关的工作区内容。

## 重点检查

- 没有必要或不符合本地风格的多余注释。
- 在可信代码路径上反常的防御性检查或 `try/catch`。
- 只为绕过类型问题而强转成 `any` 的代码。
- 可以通过提前返回简化的深层嵌套。
- 其他与当前文件和周边代码风格不一致的写法。

## 边界

- 除非修复明确的 bug，否则保持行为不变。
- 优先做小而集中的改动，不大范围重写。
- 最终用 1–3 句话简述结果。
