# pstack 中文版 · Codex 本地版

基于 Lauren Tan 的 [Cursor pstack 0.15.51](https://github.com/cursor/plugins/tree/main/pstack)，本分支独立维护 Codex 适配。

## 安装

本地试用请直接看[本地试用与维护](#本地试用与维护)。以下命令安装远端已推送的版本。

```sh
codex plugin marketplace add steven123397/pstack-ports --ref codex
codex plugin add pstack@pstack-ports
```

在新会话中输入 `$pstack:poteto-mode` 显式调用。PowerShell 命令行传入技能名时使用单引号。60 个技能中仅 `setup-pstack` 允许隐式发现，其他技能仍可通过完整名称调用。

在新会话中输入 `$pstack:setup-pstack`，选择项目级或用户级注册三个角色（Python 3.11+）。想节省 Astra 额度，可输入 `$pstack:setup-pstack 启用任务分级，常规任务用 6.2 Sol high，工程判断跟随主会话`。主会话可选 6.3 Astra medium。普通安装默认继承。更新插件后重跑配置，卸载前先让该技能移除托管角色。手动修改过的文件会保留。本地模式支持分批派发和工作树隔离。PR 工作流使用本地监视器。

## 本地工作流

- 单人开发可以直接输入 `$pstack:poteto-mode 复现这个问题，补回归测试并验证修复`。需要委派时使用本机 Codex 子代理。
- 并行改动时用 `$pstack:swarm`，每个写入者独占一个 Git 工作树。端口、磁盘和算力仍然共享。并发不足时分批执行。
- 暂停时指定任务名，例如 `$pstack:poteto-mode 按 Pause safely 暂停，任务名为 ui-fix`。从同一仓库的新会话或工作树中用 `$pstack:poteto-mode 按 Session pickup 继续 ui-fix`。本地交接文件不会随 push 同步。
- 角色、隔离和交接脚本使用 Python 3.11+ 和 Git。GitHub 监控另需 Bun 和已登录的 gh。巡检需要保持本机唤醒并具备可用的定时工具。Slack 自动化 [Benny](plugins/pstack/automations/benny/README.md) 单独配置，默认关闭。

## 本地试用与维护

在本分支根目录依次执行以下命令。

```sh
codex plugin marketplace add .
codex plugin add pstack@pstack-ports
```

使用干净检出，避免把本地依赖复制进缓存。

- 更新 Git 市场用 `codex plugin marketplace upgrade pstack-ports`，再执行安装命令并确认新会话已刷新。
- 本地市场更新后重新执行 `codex plugin add pstack@pstack-ports`。回退时先卸载，切换到已验证版本的干净检出并从该目录重新安装。如需更换市场路径，先移除旧市场。
- 卸载前先停用已配置的巡检和 Benny，移除托管角色。卸载用 `codex plugin remove pstack@pstack-ports`。移除市场用 `codex plugin marketplace remove pstack-ports`。
- [技能目录](plugins/pstack/README.md) · [本地验收](docs/codex-platform-notes.md#p8-本地版验收) · [适配计划](docs/codex-adaptation-plan.md) · [平台笔记](docs/codex-platform-notes.md) · [维护工具](tools/port/README.md)
