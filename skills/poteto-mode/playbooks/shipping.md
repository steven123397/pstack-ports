### Shipping

**最终合进主干的东西归你把关。独立验证每个 PR，只从栈底起合入连续通过的一段，合入期间别动栈结构。**

1. **先查远端，再在本机独立验证。** 按 `skill://poteto-mode/playbooks/babysit.md` 以 `check` 开头复述目标，选托管工具，查主干、栈顺序和各 PR 状态。查状态不授权合入。主对话从第一轮起按 `skill://show-me-your-work` 记检查点。

   主对话核实并取回每个 PR 的 parent 和 head，按 `skill://poteto-mode:raw` 的「指定版本的本地隔离」给每个 PR 派一名**没写过这段代码**的新 `poteto-agent`，用 `isolated=True, apply=False, merge=False`。遵守工人首行和入口全文要求，按 `swarm workers` 行显式传 `model`。在 `brief` 里列出两个完整 SHA 和同一套真实用户操作。工人在原生副本内依次检出、核实并实跑 parent 和 head，分开两版的输出与缓存，换版前确认干净。能独立验证的通道可以拆席。结束时在干净副本切回初始提交；检出造成的差异不作为修复补丁。

   逐席收齐判定 `PASS`、`PASS+NOTES` 或 `FAIL`，核实两端 SHA、步骤和证据，先把证据交回主对话，原生副本由 OMP 回收。获准评论后由主对话贴到对应 PR。缺席、阻塞、CI 全绿或机器人批准都不能替代独立判定。
2. **从栈底划定连续通过的序列。** 从最底端第一个未合 PR 往上，遇到首个没有有效 `PASS` 或 `PASS+NOTES` 的就停。此前的一段是本轮可合入序列（verified run），最后一个是上限（ceiling）。序列为空就不合。上层即使通过也得等。若某分支既不包含也不依赖下层代码，可在本轮合入之外获准后移到主干上单独处理，必须重新独立验证。
3. **复用旧判定前核对补丁。** 链式 rebase 会换 SHA。分别对判定时和当前的完整 PR 补丁运行 `git diff <当时的分叉点> <对应head> | git patch-id --stable`，比较非空输出的第一列，不能只比末次提交。`patch-id` 忽略空白，空白影响行为、底座依赖变化或无法确认补丁等价时重验受影响通道，不能靠两个空结果或相同 ID 放行。

   若仅测试、文档或 lint 配置有差异，逐条检查通道（lane）比较两版实际运行的构建产物。只有除噪声外完全一致的通道才能沿用。噪声只认判定 SHA 连建两次也出现的差异或内嵌的 commit SHA，逐类列出涉及的文件。改过的测试、文档和配置仍须重新检查和审查。没有可比产物（如直接起 dev server）、发生其他漂移或无法证明等价的通道一律重验。
4. **一次只合最底端的未合 PR。** 逐次回读，确认 base 是主干、当前 head 仍有有效判定、CI 和审批等平台门禁都通过。获准合入后执行 `origin pr merge <pr>` 或 `gh pr merge <pr> --squash --match-head-commit <已验证的当前head-SHA>`。Origin 会连下层一起合，GitHub 会合进当前 base。只有获准且判定覆盖当前 head 时才能启用 `--auto`。命令成功、排队和开启自动合入都不算落地。用 `origin pr view <pr>` 或 `gh pr view <pr> --json state,mergedAt,baseRefName,headRefOid` 回读，确认是已验证的 head、状态为 merged 且 base 是主干。

   父 PR 落地后，只迁移序列内的下一个子 PR。分别核对改 base、改写分支和推送授权。若平台没有自动改指主干，用 `origin pr edit <pr> --base <trunk>` 或 `gh pr edit <pr> --base <trunk>`。只把子 PR 自己的补丁移到最新主干上，用 `--force-with-lease=refs/heads/<子分支>:<迁移前核实的远端SHA>` 推送，共享分支强推前必须停下等确认。按第 3 步复核判定，重查门禁再合。
5. **监视固定序列，不重排栈。** 除第 4 步迁移外，不改分支或 base。按 `skill://poteto-mode/playbooks/autonomous-run.md` 由主对话派只读监视席，限时等待。GitHub 沿用 **Babysit** 的仓库、启动器和参数约定，运行 `bun "$skill_dir/scripts/watch-pr/watch-pr" --queued-stack --stack-prs "$stack_prs" --timeout <秒数>`。`stack_prs` 是本轮从底到上限的逗号分隔编号，重启仍传原列表。用 `bash` 后台任务的 `notify` 匹配 `ADVANCE` 行，通知主对话回读并推进第 4 步，不等整队 `COMPLETE` 才处理下一层。只有终态 `COMPLETE` 表示整队已合入，仍须逐个确认落点。Origin 每次 `origin pr checks <pr> --watch` 返回后用 `origin pr view <pr> --checks` 回读。醒来或恢复时按第 3 步复核变化的 head。卡住先查原因，不盲改栈。
6. **合到上限就停。** 要再往上合，从第 1 步重新取得验证判定。

**Reply：** 连续验证通过的序列及其上限 PR、每个 PR 的判定和验证代理、实际已合入的 PR 及回读确认方式，以及下一个断链缺口需要补什么。
