### Visual parity

**像素级等价对齐归你把关。基线就是规格标准，绝不许碰基线。** 等价与否靠图像 diff 判定，不靠肉眼估摸。

1. 动任何迁移之前先建立基线。优先按项目验证 Skill（通常在 `.omp/skills/verify-*/`）和对应的 Feature Map 驱动真实界面。否则 Web 用 `eval` 工具的 `browser`，桌面和 IDE 用 `computer`。搭好视觉回归 `harness`，固定渲染环境、视口、缩放、字体、数据和截图时机，逐组件列出状态并抓取现有实现的各状态截图。比对两套实现时也抓目标端，分开存放基线图和待测图。没有基线就不能开始迁移，更不能宣称对齐。
2. 写明并死守防偷懒红线。基线建好后不许改 `harness`，不许篡改或重录基线图，不许为了凑过 diff 而强改组件结构。要是觉得基线图本身有问题，停下来问人，绝不擅自改基线。
3. 一次迁移一个组件。共享底层原语是前置阻塞项，先迁移、验证并集成，再从同一起点并行迁移独立组件。每个组件一名主理代理（`owner`），独占一个隔离工作目录和输出位置，遵循 `skill://principle-separate-before-serializing-shared-state`。主对话按 `skill://swarm` 用 `eval` 工具的 `agent()` 统一派发，逐席设置 `isolated=True, apply=False, merge=False`，不自动回写。遵守 `skill://poteto-mode:raw` 的 Subagents 一节和工人首行要求。每席写清组件范围、基线位置、状态清单和验收标准。主对话逐席审查补丁，无法隔离的真实界面由主对话串行驱动。
4. 逐组件按 **Autonomous run**（`skill://poteto-mode/playbooks/autonomous-run.md`）推进。每轮在同一个真实运行端用冻结的 `harness` 重抓待测组件的全部状态，与各自的基线图逐像素对比。尺寸不同或任一像素值不同都算失败。保存待测图、差异图和差异像素数，追查偏差来源，修完重测。需要等待渲染或比对作业时，给事件等待设有限超时；后台命令用 `bash` 设 `timeout`，用 `wait` 等自己的作业并核对实际产物。超时、缺图、漏测状态或测错端都不算通过。只有该组件所有状态的像素 diff 都归零才算对齐。集成后对受影响的组件复验，不放宽判定条件。
5. 按单个组件或安全批次执行 **Opening a PR**（`skill://poteto-mode/playbooks/opening-a-pr.md`），遵守用户对提交和发布的授权范围。

**Reply：** 已迁移的组件、每个组件各状态的像素 diff 结果、基线 `harness` 和实证产物的位置，以及还剩哪些未迁或未通过。
