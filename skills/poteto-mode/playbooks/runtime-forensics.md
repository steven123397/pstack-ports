### Runtime forensics

**诊断归你把关。直接给活进程打点取证，别对着源码干猜。** 交付物是带出处的诊断结论，不是直接改代码。

1. 在匹配的真实运行端上抓取活信号：CPU 空转抓 CPU profile，内存泄漏抓 heap snapshot，视觉卡顿或闪烁抓 CDP trace。拿真实产物说话，不靠猜。项目验证 Skill 提供了抓取入口就优先用它。Web 用 `eval` 工具的 `browser`：`browser.open` 接上目标页后，`profileStart`/`profileStop` 抓 CPU profile，`traceStart`/`traceStop` 抓 trace；heap snapshot 等未封装成 helper 的信号，在 `tab.run` 里经 CDP 会话抓取。桌面应用用 `computer` 锁定窗口与现象，再用系统采样工具抓取。CLI 或服务直接对目标进程用对应运行时的采样器（如 Node Inspector 的 `Profiler`），记录负载、采样窗口和产物路径。当前端不支持所需抓取 API 时如实报缺项，不把没抓到的信号当成已抓到。
2. 把原始产物压缩出确凿元凶：热路径上的具体函数、从泄漏对象指回 GC root 的引用链、没输入却在空转的循环。大体积产物丢给子代理去解析（遵循 **principle-guard-the-context-window** `principle`），主线程只留浓缩后的结论。用 `task`（`agent: "poteto-agent"`）派发，传产物文件路径而非产物内容；按 `skill://poteto-mode:raw` 的 Subagents 一节选模型和档位（机械解析从 `swarm workers` 行取），传精确 `model`。遵守工人首行和入口全文要求。深度 1，需要再拆分就把分片、依赖和基线报回主对话统一派发。
3. 信结论前先证明作用机制。通过浏览器 tab 的 `evaluate` 给运行中的进程注入探针（相当于 CDP eval），或在不重启的情况下热打补丁验证，用最低成本坐实假设。非浏览器进程优先用已有诊断开关或计数器做同进程对照；记下切换前后的实测信号。无法做机制验证时只报假设。借用用户真实 tab、注入探针和热打补丁都守在宿主审批与用户授权范围内，未经许可不导航、不改动借用的会话。
4. 把结论映射回源码位置：文件名、符号名，以及实际分配内存或调度任务的那一行。
5. `throughput checkpoint` 保持一行：`throughput checkpoint: n/a, read-only forensics`。

**Reply：** 抓到的信号、浓缩后的核心发现、如何验证的作用机制、源码精确位置以及产物路径。除非用户明确要求，否则不动手修；查明原因后再转交 `Bug fix` 或 `Perf issue`。