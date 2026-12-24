### Opening a PR

附在其他所有 `playbook` 末尾调用。新任务按 `skill://poteto-mode:raw` 的「指定版本的本地隔离」从核实的主干（叠栈时用上一层）开始，已在主理代理的独立副本就沿用，不再开一份。接手已有改动时先核对当前分支、基线和完整差异，别从主干重开丢掉待交付的工作，也别混入无关改动。

每次提交前，读并执行 `skill://deslop` 清理本次 `diff`。获准提交后，先读 `help://eval/commit`，用 `eval` 工具的 `commit.draft()` 只选取你和子代理本次的改动，再用草案的 `commit()` 提交。需要整理时，仅在获准改写的本次私有分支上用 rebase 拆成可独立合入的小步，再复验。送审前执行 `skill://no-comments`。

标题格式为 `type(scope): subject`，核心改动落在具体符号上时直接点出真实符号名。正文写成一分钟就能看完的简报，控制在 40 行以内，按以下顺序使用 `##` 小节标题并省去空节：`## Why`（以用户目标开篇）、`## What changed`、`## Scope`、`## Tradeoffs`（只写评审人会追问的被否决备选方案）、`## Blast Radius`、`## Verification`。验证日志、运行记录和长表格按 `skill://poteto-mode/worker.md` 另放，正文只贴链接。

后续依赖 PR 通过设置 base 分支叠栈，每个 PR 以上一层的分支为 base。分别核对提交、推送和开 PR 的授权，本地写入不等于获准对外发布。未获外部写入授权时，只在本地交付改动、拟用的 base、标题和正文，说明哪些操作尚未执行。不推送、不开 PR，也不发评论。

发布前核对远端、base、具名 head 分支和实际要推送的提交。隔离副本不是远端分支，不把 `ovnfs land` 当作推送。获准开 PR 时直接以 ready for review 状态打开，绝不开 draft。调用当前会话可用的 PR 创建工具时传 `draft: false`；没有这类工具时，用不带 `--draft` 的 `gh pr create`，或者在 Origin CLI 能解析当前仓库时用 `origin pr create --status open`。工具会代为推送分支时，也要先有推送授权。回读 PR 的 URL、base、head 和 `isDraft`，未确认就不报成功。开出 PR 不会自动启动 **Babysit**。
