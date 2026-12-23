---
name: how
description: "Use for \"how does X work\", code walkthroughs before changing something, and placement / ownership / layering questions (\"where should this live\", \"which package owns this\", \"is this the right layer\"). Explains subsystem architecture, runtime flow, onboarding mental models. Use why for motivation."
disable-model-invocation: true
---

# How

探索代码库，回答「X 是怎么工作的？」这类问题。

如果范围有歧义，先说明你的理解再直接开查，用户随时可以纠偏。

## 1. 摸排并讲解

用 `task` 派一个默认通用子代理（省略 `agent`），要求它只读探索代码库，一趟完成探索和讲解。把用户的问题和下面这段 `brief` 一起交给它：

> 你正在为一位资深工程师撰写架构讲解。探索代码库并写出一份清晰说明，让不熟悉这块领域的资深工程师读完就能建立起扎实的心智模型，对架构摸得足够透，读完就能放心上手改代码。你对代码库仅有只读权限。

## 2. 呈现结果

把子代理的产出直接呈现给用户。为了更清晰或衔接当前对话上下文，可以做轻微润色，不要大幅重写。
