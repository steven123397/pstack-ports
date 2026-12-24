### Worktree cleanup

**先做只读审计。目录不等于垃圾，审计结果不是删除许可。** 默认保留无法确认归属、活跃状态或可恢复性的工作区。

1. **记录现状。** 用 `df -h <仓库路径>`（Windows 可用 `Get-PSDrive -PSProvider FileSystem`）记录相关卷的剩余空间。按 `skill://principle-build-the-lever` 和 `skill://principle-encode-lessons-in-structure`，从 `omp skill list --json` 取已核实的 `poteto-mode` 的 `baseDir` 作为 `skill_dir`，在目标仓库运行 `node "$skill_dir/scripts/worktree-audit.mjs" [-b <基线>] [--pr] [仓库路径]`。POSIX 也可用 `sh "$skill_dir/scripts/worktree-audit.sh"` 传同样的参数。大仓库放后台，收齐输出再判断。

   默认只查本地 `origin/HEAD`、`origin/main`、`origin/master`，基线不同就传 `-b origin/<branch>`。审计不 fetch。获准查询托管服务时加 `--pr`。表中大小是逻辑字节，年龄按 HEAD 算，远端列仅代表本地跟踪引用，PR 按分支名匹配，合入列只判断祖先关系。squash、同名分支、过期引用或查询失败都必须另核当前 SHA、基线、远端 PR 和未推提交。`?` 不代表空。
2. **交叉核对占用。** 按 `skill://principle-prove-it-works` 对照 `git worktree list --porcelain -z`（旧 Git 不支持 `-z` 时去掉该参数，路径有歧义则保留）、`omp worktree list --json` 和每个相关源目录下的 `ovnfs --json ls .`。Git 工作树、OMP 管理目录和 ovnfs 挂载分开认领。同一路径归属冲突先保留。`hold-*` 有明确保留理由，`verify-session` 也未获放行。主工作树、当前目录、锁定目录、活跃挂载一律不删。孤立标记、没有查到记录或旧时间戳都不能证明无人使用。
3. **查最近的会话。** 核对用户置顶、活跃及待恢复会话和 `proc://` 的任务。读 `help://eval/archive`，用 `eval` 工具的 `archive` 仅查获准的当前项目，按完整目录边界、挂载名和席位 ID 找最近使用记录，核对真实调用和产物，补记最后使用时间与会话。大量记录按 `skill://principle-guard-the-context-window` 和入口 Subagents 派只读席分查。不要为审计开隔离副本。检查停放主理席、验证组、兄弟副本以及只有隔离区里才有的补丁和提交。归档不是实时活跃或置顶清单。工具拿不全，就向用户核对；无法排除占用的保留，不能判可删。
4. **把潜在损失说清楚。** `wip:N` 展示暂存和未暂存的差异，`scratch:N` 列全未跟踪文件，两者可能并存。另查被忽略文件、子模块、未推提交和 detached HEAD。逐项确认恢复来源。列出确切目标、占用证据和损失，等用户明确批准本次删除集合。若只要求审计，到此为止。
5. **按归属逐个清理。** 获准后临操作前复核路径、HEAD、脏状态、会话和授权，任一变化就停。普通 Git 工作树用 `git worktree remove -- <完整路径>`，锁定或拒绝删除时先查原因，不升级为强删。OMP 管理的工作区优先由宿主回收；`omp worktree clear --dry-run --json` 仅预览，只有实际候选全集已逐个核实且与授权完全一致才可清理，不用 `--all`。独立 ovnfs 副本仅在确认源目录、名称、会话和变更已保全后，用 `ovnfs rm <名称>`；不把挂载点交给 Git 或递归删除。残留目录和失效登记单独审计，不批量 prune。重列清单并复测相同卷的空间。
6. **另查空间大户。** 仅在适用平台盘点模拟器、Xcode DerivedData、DeviceSupport 和包管理器缓存。macOS 先看 `xcrun simctl list`、`xcrun simctl --set testing list` 和 `xcrun simctl runtime list`，逐个核对并获准后再清。OMP 的会话、隔离产物和恢复记录不是普通缓存。

**Reply：** 清理前后可用空间与实际回收量、删除的工作区、保留项及逐项理由、未能核实的范围。仅审计时不把逻辑大小当成已回收空间。
