---
name: principle-type-system-discipline
description: "Apply when designing types, reviewing a function signature, or writing code in any statically-typed language. Make illegal states unrepresentable, brand semantic primitives, parse external data at boundaries, exhaust variants, derive from authoritative schemas."
disable-model-invocation: true
---

# Type System Discipline

让编译器直接拒掉不可能的状态、张冠李戴的基础类型和漏掉的分支变体。

- **用 Branded Types 区分语义不同的基础类型。** 只要两个参数底层共享同一基础类型但业务含义不同，就各自建独立类型，在构造时校验一次。
- **外部数据未经解析前一律视为无类型。** JSON、RPC 载荷、CLI 参数、配置、环境变量和数据库行，统一在系统边界经过解析函数转成强类型模型。
- **从权威 schema 派生类型。** 只要已有 schema 文件定义数据形状，直接从中派生类型，绝不手写一份平行副本。

关于 TypeScript 具体写法，参见 **typescript-best-practices** `skill`。
