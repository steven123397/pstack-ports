### Feature

**设计归你把关。负责规划、审查和验收。** 具体写代码派出去，你留在主控位带队。

1. 顺着代码追踪受影响的子系统。
2. 跑 `skill://architect` 敲定设计形状。
3. 在待办清单里写下 4 项 `throughput checkpoint`。如果某一项确实用不上（比如只改单文件、无需扇出），也必须留着这一条并写明 `n/a: <原因>`，绝不能直接删行。
   - **Blocking first steps（前置阻塞项）。** 必须先过的卡点放在并行扇出之前。
   - **Independent workstreams（独立并行流）。** 互不重叠的文件、服务或层级全部并行，有共享写入的才串行。
   - **Shared mutable state（共享可变状态）。** 默认先把操作目标拆开（遵循 **separate-before-serializing-shared-state** `principle`），只有存在真实业务不变量时才加串行控制。
   - **Smallest safe decomposition（最小安全拆分）。** 如果最后觉得只用单个工人最稳妥，写明为什么。
4. 主对话按 `skill://poteto-mode:raw` 的 Subagents 一节派发实现。用 `task`，设置 `agent: "poteto-agent"`，从 `feature, refactoring` 行取模型并按活定档，传精确 `model`。遵守工人首行和入口全文要求。`brief` 给出精确范围：文件路径、按 **principle-model-the-domain** 选定并写明的数据结构形状与组织形式（用状态机代替满地布尔值、用查表或注册表代替一堆分支、用强类型模型代替到处假设同一形状，必须在子代理写逻辑前敲定），以及可检验的验收标准。并行分片划清独占文件。需要先审后合时，按 `help://eval/agents` 用 `eval` 工具的 `agent()` 隔离并关闭自动回写，主对话核对实际补丁后再集成。如果实现上存在多种都站得住脚的形态（错误处理方式、抽象层级、测试组织），改走 `skill://arena` 委派，让各路 `runner` 把备选方案摆到台面上，并由 `cross-judge` 护航选型。这是一条死规定：不能拿 `skip: <原因>` 逃避，也不能用 Laziness Protocol 当借口跳过（这样拆出来的收益是实现与审查分离，不是省行数）。即便是被禁止再派代理的当前子代理，也要自己直接管好 `diff` 并维持同样的审查隔离感；需要更多席位时把分片、依赖和基线报回主对话统一派发，不要回一条「正在等待嵌套代理」的空话。动手只做精准外科手术式修改；改自上游衍生文件时，重新对照上游源码核对。如果顺手改好了共享底层原语，同步迁过去覆盖所有调用方并逐一验证。获准提交后小步勤提交；先读 `help://eval/commit`，用 `eval` 工具的 `commit.draft()` 只提交你和子代理本次的改动，不卷入用户自己的修改。
5. 在匹配的真实运行端（`surface`）上做实跑验收：优先用项目验证 Skill 实操，否则 Web 用 `eval` 工具的 `browser`，桌面和 IDE 用 `computer`，交互终端用真实 PTY（见 `skill://poteto-mode:raw` 铁律）。报 `inconclusive`（结论未定）或测错了端，一律不算通过，必须如实标出。
6. 整理成小步、有序的 commit，把后续依赖拆进叠栈 PR。遵循 **sequence-verifiable-units** `principle`，每写完一小单元就验证并提交，再做下一单元。
7. 如果这套设计还有争议，合入发布前先跑一遍 `skill://interrogate`。
8. 收尾执行 **Opening a PR**（`skill://poteto-mode/playbooks/opening-a-pr.md`）。遵守用户对提交和发布的授权范围；获准开 PR 时按 `skill://poteto-mode/worker.md` 的规范以 ready for review 状态打开，不开 draft。

代码强耦合的活（比如单个功能或单次迁移）交给单个负责到底的主理代理（`owner`），把上面的 4 项检查点内联进它的待办；跨过前置阻塞阶段后需要并行扇出时，由主理代理把分片、依赖和基线报回主对话，主对话统一派发（深度 1），不在工人内部嵌套委派。主会话层面的直接扇出，只留给各自产出独立成果的任务（如全面审计、跨子系统调研、互相竞争的实验）。跨入新阶段时重写一次检查点。下一轮需要接力时直接重派一个新的主理代理，别在被打断的原代理上接续。

**Reply：** 交付了什么、选了什么方案及理由、4 项 `throughput checkpoint`、尚未拍板的决定。如有多种设计备选方案，用表格对照列出。
