### Worktree and simulator cleanup

1. 记录磁盘可用空间，运行 `bash scripts/worktree-audit.sh [-b <pr-base-ref>] [repo-path]`（Windows 可用 Git Bash）。默认对照 origin/HEAD。按脚本帮助可提供本项目的会话索引。缺少索引时对话占用情况未知。
2. 建议分组只是参考，不是删除许可。真正权威的是当前置顶和活跃的对话列表（遵循 `principle-prove-it-works`）。从用户那里或侧边栏拿齐这份清单，逐个交叉核对候选目录。脚本以前就曾把用户置顶对话正在用的 `worktree` 标成 `safe`，所以一切以置顶活跃清单为准。
3. 删之前核实是否仍在使用。对每一行标成 `verify-recent-chat` 或你心里存疑的目录，扇出子代理去读对话记录，汇报该对话是不是置顶或仍在进行中，以及它实际碰了哪些 `worktree`（遵循 `principle-guard-the-context-window`，对话记录体积大）。一个置顶对话常常会通过后台子代理把 `arena` 和复现目录开进旁边的兄弟 `worktree`，那些目录即使名字没出现在侧边栏里也依然在用。按 `Subagents` 一节选好子代理推理档位。
4. 遇到不可逆损失先停下来问。`wip:N` 代表有 N 处已跟踪文件的未提交改动，必须先展示 `diff` 等用户拍板，因为干净的 `worktree` 删了还能从分支恢复，未提交改动删了就彻底没了。`scratch:N` 是未跟踪的临时文件，通常能删，但也要报出文件名。按 Autonomy 原则：只处理用户授权、干净、已合入且确认无占用的目录。状态不明、含未跟踪文件或仍在使用时先保留。
5. 清理已确认的集合。复查路径与状态，逐个执行 `git worktree remove <path>`。遇到锁、残留文件或拒绝删除时停下说明，不强制清空。清完复核磁盘空间与工作树列表。
6. 模拟器和其他大头空间回收。只在对应平台列出实际占用。macOS 可检查 XCTestDevices 克隆、不可用的模拟器、Xcode 的 DerivedData 和 iOS DeviceSupport；按项目检查 pnpm、uv、brew、yarn 等缓存。确认范围与可恢复性后再清理，保留 Codex 配置、会话和用户指定保留的内容。

这是唯一一个会直接删除用户本地状态、且没有 Code Review 兜底的 `playbook`，因此上面这几道门禁本身就是审查。

**Reply：** 清理前后的磁盘空间对比与回收空间、已删掉的 `worktree` 列表，以及每个被保留目录的一句话理由（被哪个对话占用，或存在未提交改动）。
