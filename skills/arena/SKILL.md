---
name: arena
description: "Spawn N parallel candidates at the same task, pick a base, graft the strongest parts of the losers into it. Use for /arena, 'arena this', 'throw it in the arena', or when one attempt at a non-trivial artifact would lock in the wrong shape."
disable-model-invocation: true
---

# Arena

主对话负责整场比拼。派发前先用 `todo` 建立或追加六项（定框、并行扇出、跨家族裁判、选定基底、手工融合、验证）。从 `poteto-mode` 进入时，所有参赛和裁判 prompt 第一行都写 `Read skill://poteto-mode/worker.md before anything else.`。

## Phase A：定框

每位参赛代理拿到的 `prompt` 完全一致，所以这份 `prompt` 就是契约。

1. 明确说出每位参赛代理要交付什么产物。
2. 提炼评分标准，写出 3 到 6 条针对*当前*任务、具体可打分的成功准则。这套标准是你在 Phase D 挑方案的尺子，参赛代理只看任务本身，不看评分标准。
3. 读 `skill://poteto-mode:raw` 的 Subagents 一节。按 `/skill:setup-pstack` 常驻规则的 `arena runners` 行逐项派发，缺行用该节同名默认列表。保留顺序、重复项和面板档位。`auto`、`inherit-parent` 显式传父模型，已知固定档位也传入。只传精确 `model`，不叠加 `effort`。工具列出的角色档位不是授权上限。预检被拒时，只有操作者已允许才改用同家族最接近的合法选择器，否则裁掉该席并说明；不足两席则停止比拼。需要探索多条方向时可增席；瓶颈在生成多样性而非判断力时可重复同一模型。
   - 家族按模型 ID 判断，去掉 provider、路由、档位及开头的 `cursor-`，最长前缀优先匹配 `claude-fable-*`、`claude-*`、`gemini-*`，其余取首个连字符前的文本。厂商另判：Fable 与 Opus 都属 Anthropic，GPT 属 OpenAI，Gemini 属 Google，Qwen 和 DeepSeek 不同厂商，百炼只是网关。
4. 读 `skill://principle-separate-before-serializing-shared-state:raw`。每席从同一基线出发，在独占的隔离目录使用相同相对输出路径。评分标准只留在主对话，不写进工人可见的目录、共享材料、任务说明或上下文。

## Phase B：并行扇出

给所有通用工人同一份任务说明、共享摸底材料路径和隔离目录内的输出路径，要求交出目标产物和简短设计缘由，写明考虑和拒绝了什么。不要让参赛者读取父会话、其他席位记录或评分材料，也不要让它们提交或回写。

按 `skill://swarm` Phase B 中 `eval` 工具的 `agent()` 隔离方式，在一个单元内先创建全部句柄再整组等待。省略 `agent`，每席 `isolated=True, apply=False, merge=False`。逐席核对终态、模型和产物。普通 `task` 仅设 `isolated: true` 可能自动回写。没有隔离支持时，纯文稿可用工作区外临时目录下的独占编号子目录；需要隔离源码却无法隔离时报告阻塞。

收齐后用编号而非模型名标记每份产物。若返回补丁，检查路径和内容，在同一基线的独立 `ovnfs` 副本里还原完整候选，不能只看摘要或增量。给裁判提供可读的编号路径。验证结束后清理本次临时副本，不合入任何候选分支。

如果某位参赛代理没有交出任何产物，用剩下的 N-1 份继续推进，并记下这次缺席。

## Phase C：跨家族裁判

等 Phase B 所有席位进入终态后，从 `arena cross-judge pool` 行按序只选一位与**父会话**不同厂商的真实模型，缺行用 Subagents 同名默认池。跳过 `auto`、`inherit-parent` 和无法确认异厂商的席位。若父模型本身未知，按上游约定取第一个真实模型并注明未校验厂商。选择器被拒时，有明确授权才试同家族最近合法档位，否则顺移下一位异厂商候选。无可用者就跳过裁判并说明，不换成同厂商。

用内置只读 `scout` 和选定的精确 `model` 后台派发一次，明确只准 `read` 任务材料与编号产物，不执行、不修改、不调用 MCP。此时才给裁判评分标准，不给选手身份或主评偏好。裁判按编号逐项打分并推荐基底，同时你独立执行 Phase D。核对实际模型与读取记录，不能把提示约束当权限沙箱。

## Phase D：选定基底方案

拍板之前，把每一份候选方案从头到尾读完。照着评分标准逐项打分，别凭整体感觉拍脑袋，并把你的打分和 Phase C 跨家族裁判的结论对照。双方看中同一份基底，就是强确认；一旦出现分歧，说明你们俩里有人带了偏见，或者评分标准本身有歧义，把双方理由都读透再做决定。

挑出未来维护者最容易扩展、且最不容易破坏不变量的那份基底。两份难分高下时，按 `skill://principle-laziness-protocol:raw`，优先选边界更清爽或 API 更小的那份。

## Phase E：手工融合（嫁接）

把每一份落选方案再过一遍，挑出真正值得吸取进基底的闪光点，每份落选方案通常只取一两处，别大段照搬。按 `skill://principle-redesign-from-first-principles:raw`，亲手把每一处优点揉进基底里，让最终方案在单一心智模型下保持自洽，绝不要机械粘贴拼接。

如果各候选方案不约而同收敛到了同一种形态，说明共识很强，记下这一事实并直接交付共识方案，无需强行嫁接。如果各方案天差地别、完全发散，说明 Phase A 定框没写清楚，回去重新定框重跑，别拿分歧硬取平均值。

## Phase F：验证

按 `skill://principle-prove-it-works:raw`，像验收任何其他产出一样实跑验证这份综合产物。如果验证暴露了擂台里漏掉的问题，要么是 Phase A 定框有误（回去重新定框重跑），要么是某份候选方案其实抓到了但你在嫁接时漏了（回到 Phase E 补上），绝不要糊弄掩盖。

## 交付产物

交付一份综合定型后的产物，旁边附一份简短的综合说明，写明选定的基底方案及理由、跨家族裁判的判定结论（或说明 Phase C 跳过了裁判）、每一处手工融合的来源候选方案、拒绝了什么及原因、是否出现方案收敛或参赛代理缺席，以及最终验证结果。
