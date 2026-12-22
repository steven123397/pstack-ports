# pstack 中文版 · Codex 移植预览

基于 Lauren Tan 的 [Cursor pstack 0.15.51](https://github.com/cursor/plugins/tree/main/pstack)，本分支独立维护 Codex 适配。

## 安装

```sh
codex plugin marketplace add steven123397/pstack-ports --ref codex
codex plugin add pstack@pstack-ports
```

在新会话中输入 `$pstack:poteto-mode` 显式调用。PowerShell 命令行传入技能名时使用单引号。60 个技能中仅 `setup-pstack` 允许隐式发现，其他技能仍可通过完整名称调用。

在新会话中输入 `$pstack:setup-pstack`，选择项目级或用户级注册两个角色（Python 3.11+）。默认沿用父会话模型。更新插件后重跑配置，卸载前先让该技能移除托管角色。手动修改过的文件会保留。本地核心工作流已完成首轮适配。并发调度、云端派发、PR 自动化和历史记录仍待验证。

## 本地试用与维护

在本分支根目录执行 `codex plugin marketplace add .`，随后按上面的安装命令添加插件。使用干净检出，避免把本地依赖复制进缓存。

- 更新 Git 市场用 `codex plugin marketplace upgrade pstack-ports`，再执行安装命令并确认新会话已刷新。
- 卸载用 `codex plugin remove pstack@pstack-ports`。移除市场用 `codex plugin marketplace remove pstack-ports`。
- [技能目录](plugins/pstack/README.md) · [适配计划](docs/codex-adaptation-plan.md) · [平台笔记](docs/codex-platform-notes.md) · [维护工具](tools/port/README.md)
