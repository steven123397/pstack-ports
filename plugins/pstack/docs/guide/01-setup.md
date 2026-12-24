# 安装与配置

## 安装

```sh
codex plugin marketplace add steven123397/pstack-ports --ref codex
codex plugin add pstack@pstack-ports
```

在新会话中输入 `$pstack:poteto-mode` 显式调用。PowerShell 命令行传入技能名时使用单引号。59 个技能中仅 `setup-pstack` 允许隐式发现，其他技能仍可通过完整名称调用。

## 注册角色与选择模型

运行 [`$pstack:setup-pstack`](../../skills/setup-pstack/SKILL.md)，选择仅当前项目或当前用户。注册需要 Python 3.11+。项目级角色只在受信任的项目里加载。新会话中检查是否能看到 `poteto-worker`、`poteto-agent` 与 `comment-sicko`，分别负责常规执行、工程判断和注释清理。

默认跟随父会话。可分别指定宿主支持的模型和推理档位，或恢复继承。速度由宿主管理。插件更新后重跑配置，卸载前用同一技能移除托管角色。遇到同名配置或手动改动时，先核对差异，脚本会保留原件。

## 要不要顺手生成验证 `skill`

配置快结束时，`$pstack:setup-pstack` 会检查你当前项目里有没有办法实跑验证应用行为（比如现成的 `verify-*` skill 或其他测试 `harness`）。如果都没有，它会问你一次要不要用 [`/create-verification-skill`](../../skills/create-verification-skill/SKILL.md) 自动生成一份。

选要，它会在 `.agents/skills/verify-<app>/` 写出一套项目本地 `skill`，教代理怎么像真实用户那样操作你的应用，并在交给你之前先实跑验证一遍确认这套 `skill` 自己能跑通。选不要，配置就直接往下走，以后随时可以手动跑 `/create-verification-skill`。详细用法见 [实跑验证与合入 PR](./06-verify-and-ship.md)。

如果你刚上手 `pstack`，强烈建议选「要」。能自己验证结果的代理会一直修到检查通过为止；不能自己验证的代理，每次改完都得交回你手里肉眼排查。整份指南里，投入产出比最高的就是这套验证 `skill`。

接着，如果项目里还没有形式化验证 `skill`，配置流程还会问你一次要不要用 [`/create-formal-verification-skill`](../../skills/create-formal-verification-skill/SKILL.md) 生成一份。普通单测只测得到人想出来的用例，而形式化验证 `skill` 会在划定范围内穷尽检查某条关键属性（比如「同一个任务绝不会同时跑两份」）。如果你的代码涉及并发、重试、状态机或解析器，且一旦出 bug 代价很大又很难靠单测撞出来，就选「要」；否则先选「不要」，等以后需要了再补跑。详细说明见 [实跑验证与合入 PR](./06-verify-and-ship.md)。

全部配完后，记得新开一个对话窗口，在新会话检查角色配置。

## 控制好 token 成本

`pstack` 会在子代理和多模型评审团上多花不少 token，这是换取严谨性的代价。想省着点花，可以这么调：

- 用 `$pstack:setup-pstack 启用任务分级` 将常规执行设为 6.2 Sol high。主会话可选 6.3 Astra medium。已有工程角色覆盖会保留，想让它跟随主会话时单独恢复继承。
- 需要时恢复继承，模型与主对话保持一致。
- 仅在工作流允许时减少评审席位，保留最低人数和独立验证要求。

## 跑通你的第一个任务

挑一个真实但不大的小需求，像跟同事口头交代那样发出去：

```text
$pstack:poteto-mode 给这个命令加一个 --json 参数。普通文本输出要保持逐字节不变。两种格式都验证一遍。
```

留意看待办清单。排在最前面的几项就是自动匹配到的 `playbook` 步骤（这条 `prompt` 会命中 `Feature` playbook）。

之后正常接着聊即可。另开会话时请重新显式选择技能，并提供原任务范围和验证进度。

下一篇：[用 `$pstack:poteto-mode` 统领任务](./02-poteto-mode.md)。
