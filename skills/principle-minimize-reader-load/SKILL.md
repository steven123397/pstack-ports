---
name: principle-minimize-reader-load
description: "Apply when reviewing or shaping code that's hard to trace. Count layers between question and answer, and hidden state in the reader's head; collapse one-caller wrappers and shrink mutable scope."
disable-model-invocation: true
---

# Minimize Reader Load

读者心智负担是指看懂这段代码需要耗费的脑力。它由两条彼此独立的维度决定：从问题追到答案要跳多少层，以及读者脑子里必须记住多少隐藏状态或可变状态。两条维度都要守住。

- 拆平只做透传的层级，包括只有一个调用方的包装层、没有第二种实现的适配器，以及纯转发方法。直接内联。
- 收缩状态作用域。返回值优于原地修改，局部变量优于字段，字段优于模块级状态，模块级状态优于全局变量。能推导出来的值就现场推导，不要手动同步。
- 一条不变量只在边界上确立一次，不要在每个使用方里重复声明。

检验标准是，一位新读者能不能在 30 秒内答出「X 从哪来」和「谁能改 X」。答不出来就减层级或缩状态。
