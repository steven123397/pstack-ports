# pstack-omp

<img src="./assets/logo.png" alt="pstack" width="96">

[Lauren Tan（poteto）的 pstack](https://github.com/cursor/plugins/tree/aa9d1df/pstack) 在 [oh-my-pi（OMP）](https://github.com/can1357/oh-my-pi) 上的中文移植，基于 [pstack-zh 0.15.51](https://github.com/steven123397/pstack-ports/tree/pstack-zh-v0.15.51/pstack-zh)。这是独立维护的 `omp` 分支，不是 Cursor 官方发行版。

把目标、约束和验收标准交给 `/skill:poteto-mode`。它会选一份剧本，列出步骤，按需派工，并用真实运行结果解释改动。也可以只调用一个技能，不启动整套流程。

## 安装

使用 OMP CLI，以下命令面向用户级安装。远端 `omp` 分支发布后，在终端运行：

```sh
omp plugin install "git+https://github.com/steven123397/pstack-ports.git#omp"
```

如果已有本地 `omp` 分支工作目录，改用 `omp plugin install "<该目录的绝对路径>"`。选择包含本包 `package.json`、`skills/` 和 `agents/` 的目录，不是上层仓库或单独的 `skills/`。这种安装链接本地目录，移动或删除目录会使链接失效。两种方式选一种。

运行 `omp plugin doctor`，再用 `omp skill list --json` 核对 `poteto-mode` 的 `baseDir`。新开一个 OMP 会话，先发 `/skill:poteto-help 我想排查一个偶发故障，第一条消息怎么写？`。问用法只会得到建议；明确委托工作才会开始执行。

## 开始工作

1. 可选：发送 [`/skill:setup-pstack`](./skills/setup-pstack/SKILL.md)，按可用模型确认各角色和推理预算。它不切换主对话。确认保存后，新会话读取当前用户的 `rules/pstack-models.md`（默认在 `~/.omp/agent/` 下，实际位置看 `omp config path`）。
2. 将命令放在消息开头。例如：

   ```text
   /skill:poteto-mode 调查订单重试后偶尔重复发货的原因。先只读，给出能复现的最短操作和证据，不修改代码或数据，不提交。
   ```

3. 要求实现时，说明怎样算完成，以及是否允许提交、推送、开 PR 或合入。只想看 PR 状态时，明确说「用 Babysit 的 check 模式，只查一轮」。

[主入口](./skills/poteto-mode/SKILL.md) 列出 22 篇剧本和 24 条工程原则。剧本不是单独的命令。全包 60 个技能中，只有 `setup-pstack` 允许自然语言自动发现；其他技能需显式调用或由工作流按需读取。安装不等于常驻 `poteto-mode`。包中还提供两个委派角色 [poteto-agent](./agents/poteto-agent.md)、[comment-sicko](./agents/comment-sicko.md)，以及仅针对 `.ts`、`.tsx` 的[规则](./rules/pstack-typescript.md)。

| 你想做什么 | 入口 |
|---|---|
| 选择技能、找现成提示词 | [poteto-help](./skills/poteto-help/SKILL.md) · [示例](./skills/poteto-help/references/recipes.md) |
| 读懂代码、追溯设计理由 | [how](./skills/how/SKILL.md) · [why](./skills/why/SKILL.md) |
| 比较同题方案，或分片并行 | [arena](./skills/arena/SKILL.md) · [swarm](./skills/swarm/SKILL.md) |
| 对抗审查，只报告经实跑复核的问题 | [interrogate](./skills/interrogate/SKILL.md) |
| 为项目建立应用验证或形式化检查 | [create-verification-skill](./skills/create-verification-skill/SKILL.md) · [create-formal-verification-skill](./skills/create-formal-verification-skill/SKILL.md) |
| 检查 TLA+ 模型、解读 Lean 4 证明 | [statechart](./skills/statechart/SKILL.md) |

## 运行条件

- 多代理工作流默认使用本地执行和 OMP 隔离工作区，不提供远程算力。需要可用的子代理、逐席模型授权及隔离后端。默认角色涉及 OpenAI Codex 和百炼；模型目录可见不代表已有凭证或派发权限。以当前会话的工具和 [Subagents 配置](./skills/poteto-mode/SKILL.md) 为准。
- 依赖按任务准备，不必在插件根目录执行 `npm install`。PR 操作需要已登录的托管服务及对应权限；[PR 监视器](./skills/poteto-mode/scripts/) 使用 Bun。长任务的本地唤醒依赖运行中的会话，不是离线托管服务。
- `statechart` 在原生 Windows 使用 Node 22.18 至 22.x 或 23.6 及以上。TLA+ 需要 Java 和 TLC，Lean 需要 4.34.1。可指定本地工具链，或由 mise 安装；首次下载需要联网。按需用 [Pele](./skills/statechart/references/render.md) 渲染图片。视频摘要另需本机视频编码和解码能力。
- 不包含 Grok Bot 面板或 Benny 的 Slack 自动化。应用验证仍需要真实可操作的应用和相应权限。

## 更新与卸载

Git 安装用 `omp plugin upgrade pstack-omp`；本地链接直接更新源目录。卸载用 `omp plugin uninstall pstack-omp`。操作后新开会话核对入口。已生成的用户模型规则和项目验证技能不属于插件安装目录；不再使用时，先检查是否有自定义内容，再单独处理。

## 许可

pstack 采用 [MIT 许可证](./LICENSE)。另随包提供从 [cursor-team-kit](https://github.com/cursor/plugins/tree/aa9d1df/cursor-team-kit/skills/deslop) 移植的 `deslop`，保留其[独立 MIT 许可证](./skills/deslop/LICENSE)。
