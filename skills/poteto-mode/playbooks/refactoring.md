### Refactoring

**行为契约归你把关。只改结构，不改行为。** 区别于新增行为的 `Feature` 和修正错误的 `Bug fix`。

如果整理过程中暴露了缺失功能或真正的 bug，先单独拆出去，先把结构改动对着钉死的契约安全落地。允许做重新设计，但必须挑明并转去走 `Feature`。体量庞大或跨切面极广的结构大改归 `skill://figure-it-out` 管，本 `playbook` 负责聚焦型到中等规模的重构。

1. 先把行为契约钉死。顺着代码追踪受影响的子系统摸清当前行为，在动任何结构之前，先写好特征测试（characterization test）、快照或等价性校验 `harness` 锁住现状。如果这片代码原本没覆盖，先补好这颗钉子再动手。类型检查和 lint 都不算行为钉子。
2. 按 **principle-model-the-domain** 点出代码缺了什么结构。如果代码原本就已经直白清晰、局限在局部，这种「无聊但好懂」的代码留着别动。重构必须实打实删掉冗余分支或非法状态，不能只是多包一层间接跳转。
3. 写明目标形状。说出如果今天从零来写，模块布局、类型和调用图应该长什么样（遵循 **principle-foundational-thinking**、**principle-redesign-from-first-principles**）。如果目标跨越函数边界，动手挪动前先跑 `skill://architect` 敲定设计形状。
4. 先减后加。引入新结构之前，先把死代码删掉、把单调用方套壳拍平、把重复校验和孤儿引用清掉（遵循 **principle-subtract-before-you-add**）。只交付能到达目标形状的最小改动（遵循 **principle-laziness-protocol**）。任何「说不定好点」的猜测性清理一律回滚。
5. 按保持行为不变的小步推进，每一步都让行为钉子保持全绿。如果调整了内部接口，在同一波改动里把所有调用方迁完并立刻删掉旧接口（遵循 **principle-migrate-callers-then-delete-legacy-apis**），不留兼容垫片，也不留新旧并存的两条路。每次重命名都对着真实文件抽查一遍，因为工具重命名常会静默漏掉字符串、文档和反向引用里的用法。把机械改写用 `task`（`agent: "poteto-agent"`）派给子代理，按 `skill://poteto-mode:raw` 的 Subagents 一节从 `feature, refactoring` 行取模型并定档，传精确 `model`。遵守工人首行和入口全文要求，`brief` 写清精确范围（文件路径、要挪动的名字、必须守住的行为）。深度为 1 时，需要再拆分就把范围、依赖和基线报回主对话，由主对话并行派发互不重叠的分片，审查实际改动后统一验收。
6. 对着真实产物证明行为一模一样，别拿「能编译」交差（遵循 **principle-prove-it-works**）。规模稍大的调整要跑等价性验证：写脚本对比新旧输出 diff、拿录好的基线对着新代码重放，或在真实运行端冒烟实跑（优先用项目验证 Skill 实操，否则 Web 用 `eval` 工具的 `browser`，桌面和 IDE 用 `computer`，交互终端用真实 PTY）。
7. 确认这笔改动真值得留下来。评判成败的尺子是有没有降低读者心智负担（遵循 **principle-minimize-reader-load**）。如果这份 `diff` 没在任何地方让代码变得更好读，只撤销本次重构，保留用户改动。
8. 在获准提交和整理历史的范围内，把本次修改整理成小步有序的 commit：先是减法清理提交，再是结构重塑提交，最后是收尾整理。按 **sequence-verifiable-units** `principle` 排好顺序，确保每一小步独立保持行为不变且测试全绿。提交先读 `help://eval/commit`，用 `eval` 工具的 `commit.draft()` 只提交本次任务的改动，不卷入用户自己的修改。最后执行 **Opening a PR**（`skill://poteto-mode/playbooks/opening-a-pr.md`），遵守用户对提交和发布的授权范围；获准开 PR 时按 `skill://poteto-mode/worker.md` 的规范以 ready for review 状态打开，不开 draft。

**Reply：** 改了什么结构、用什么钉住原有行为、等价性证明、读者心智负担的变化，以及哪些留了下来、哪些回滚了。不得夹带新行为。
