# Codex 中文移植准备

## 基线和工作树

`main` 维护中文精译、公共工具和这份笔记。`codex` 单独提交适配改动。两者共用远程、标签和对象库，暂存区分开。普通克隆不会重建嵌套工作树。

| 项目 | 值 |
| --- | --- |
| 上游 | cursor/plugins 0.15.51 · aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb |
| 中文来源 | 8981a0b5638d2122e0bfa1d5e5e9d63b08d15130 下的 pstack-zh |
| codex 根提交 | 7575efffeea66f14f78fcb09c07c2675882cb0a4 |
| 相同的 Git 树 | e70f0fc4e6e6af4f38ddfbb72c8419eee018dbe2，共 643 个文件 |

在主仓库执行以下命令检查工作树和适配差异。第一条 diff 应为空。第二条包含后续的所有适配改动。

```sh
git worktree list
git diff --exit-code 8981a0b:pstack-zh 7575eff
git diff --stat 7575eff codex
git -C pstack-codex status -sb
```

已有本地 codex 分支且尚未检出时，用 `git worktree add pstack-codex codex` 挂载。若将来从已发布的远程分支首次创建，用 `git worktree add --track -b codex pstack-codex origin/codex`。备份或清理主目录前单独检查嵌套工作树，避免删除未提交文件。

独立工作树不会沿用主仓库的 Git 属性。Windows 首次检出有 513 个要求 LF 的文件变成 CRLF。第二次提交恢复脚本的 LF 规则，路径前缀随插件根目录调整。移动脚本时要同步检查 `git ls-files --eol`。

## 本地安装实验

Windows，Git 2.56.0，codex-cli 0.178.0。使用临时 Git 仓库和单独的 CODEX_HOME，测试插件仅含一个 example 技能。未安装真实 pstack，未启动模型。临时目录下 CLI 提示无法创建 PATH 别名，以下两条安装命令均成功。

```sh
codex plugin marketplace add <本地工作树路径> --json
codex plugin add psprobe@pslocal --json
```

市场清单位于 `.agents/plugins/marketplace.json`，插件清单位于插件根下的 `.codex-plugin/plugin.json`。更换市场条目的本地 source.path 后，在新的 CODEX_HOME 检查返回的 installedPath，包含隐藏文件。

| source.path | 实测缓存内容 |
| --- | --- |
| `./`，普通仓库 | 插件之外还复制了 .agents 和整个 .git 目录 |
| `./`，关联工作树 | 复制了 .git 文件，gitdir 仍指向原工作树的管理目录 |
| `./plugins/psprobe`，关联工作树 | 只有 .codex-plugin 和 skills |

建议分支根目录放市场清单，插件放在 `plugins/pstack/`，避免把本地 Git 元数据带进缓存。另一种可行方向是从干净的导出目录安装。尚未移动基线文件。CLI 帮助提供 `marketplace add owner/repo --ref codex`，仍需在分支发布后实测远程安装和升级。

## 适配与验收清单

保留原文、示例、触发规则、验证与停止条件。暂缓按任务分配模型、预算映射及跨厂商调度。只定义 poteto-agent 和 comment-sicko，默认省略模型和推理档位。检查宿主是否有全局覆盖。以下项目均需运行验证。

| 范围 | 验收重点 |
| --- | --- |
| 60 个技能 | 59 个显式调用技能设置 agents/openai.yaml 的 policy.allow_implicit_invocation 为 false，保留 setup-pstack 例外。测试普通对话、显式调用和内部文件引用 |
| setup-pstack 和两个代理 | 检验插件能否直接注册角色，必要时测试项目级 .codex/agents。保留本地验证与形式化验证技能引导 |
| poteto-mode | 验证 worker.md 首读、完整技能与 24 条原则的按需读取、角色复用条件、结果回收 |
| arena、swarm、interrogate | 实测独立上下文、隔离输出、并发限制和失败回收。异厂商裁判不可用时，单独记录是否改用独立同模型裁判，待定 |
| 22 个 playbooks | 检查 /loop、事件唤醒、交接和退出条件。autopilot-stack 在验证通过后不得自行合并 |
| recall、reflect、automate-me、Benny | 区分本地历史、定时任务、外部连接和云端权限。Benny 继续作为可选组件，避免自动启用 |
| 脚本和指南 | 检查 statechart、worktree-audit.sh、日志路径、命令示例和跨技能链接，分别验证 CLI 与 App |

官方参考包括[技能调用策略](https://learn.chatgpt.com/docs/build-skills)、[代理定义与继承](https://learn.chatgpt.com/docs/agent-configuration/subagents)和[自动化运行环境](https://learn.chatgpt.com/docs/automations?surface=app)。文档描述不代表本机已经通过验收。
