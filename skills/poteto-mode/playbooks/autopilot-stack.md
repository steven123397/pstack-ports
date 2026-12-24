### Autopilot-stack

按 `skill://poteto-mode/playbooks/autopilot-full.md` 执行，以下两条例外覆盖 `Autopilot-full` 中对应编号的条款。沿用原生隔离和跨轮交接规则。全程禁止合入，主对话和主理代理都不例外。

1. **用「停在验证通过」替代第 5 步。** 第 2 步的主理代理报到 merge-ready 就停手，不自行合入，也不开自动合并。主对话把 `skill://poteto-mode/playbooks/autopilot-stack.md` 和「禁止合入」写进每名主理代理的 `brief`、恢复记录和第 6 步每一轮巡检的 tick `prompt`。每次 tick、恢复或换人接手时先重读 `Autopilot-full` 和本文件，按本文件的覆盖规则继续。当每个 PR 在当前 base 上的当前 head 都已验证通过且 CI 全绿时，停止巡检，把整批 PR 交给操作者。交接后，未经操作者重新放行，谁都不许再推代码。
2. **只有某个 PR 真正建立在另一个 PR 的改动之上时才叠栈。** 这是第 3 步的唯一例外。按 `skill://poteto-mode/playbooks/opening-a-pr.md` 把子 PR 的远端 base 设为父 PR 分支，而非主干。第 2 步相应改为：只有根 PR rebase 到最新主干，每个子 PR rebase 到父分支的最新 head。下层出现新 head 时，自下而上逐层重叠所有受影响的 PR，核对并按需更新远端 base，逐层上报最新 base 和 head。重叠后按 `skill://poteto-mode/playbooks/shipping.md` 第 3 步核对完整补丁，未变的保留原判定，变了就按第 4 步复验。每次更新 base 或产生新 head，都要重新核验 CI，等当前组合全绿，不能沿用旧绿灯。

**Reply：** 沿用 `Autopilot-full` 的汇报格式，列出每个 PR 及其判定结论，代替「已合入项」。
