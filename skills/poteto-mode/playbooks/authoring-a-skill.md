### Authoring or modifying a skill

**这份 `skill` 的行文口吻和精准度归你把关。**

1. 按 `omp://skills.md` 的发现规则编写 `SKILL.md`。先用 `omp skill list --json` 确认是否已有同名技能和实际来源。修改时保留已有目录和附件，别误改安装缓存或链接源。给当前项目新建就写 `.omp/skills/<name>/SKILL.md`；用户明确要跨项目使用时，写当前 profile 的 Agent 目录下 `skills/<name>/SKILL.md`（默认 `~/.omp/agent/skills/`）。维护插件本身则沿用插件的 `skills/<name>/`。原生目录只扫描一层，不加分类目录，也不用只管自动学习目录的 `manage_skill`。
2. 校验 YAML frontmatter：`name` 与目录名一致，`description` 说明做什么、何时调用。仅显式调用的加 `disable-model-invocation: true`，不要把出现在模型目录里当成每轮必定执行。用同项目、同 profile 的新进程检查 `omp skill list --json` 和 `omp read skill://<name>:raw`，确认加载的是目标文件。逐一打开 `skill://<name>/<附件路径>` 和跨技能引用 `skill://<other>:raw`。同名覆盖或引用失效都不能算通过。
3. 结构化规则要拿实际用例跑 `/skill:<name>`，覆盖能区分对错的边界。纯主观风格类可跳过用例，不跳过发现与引用检查。
4. 仓库内的改动按 `skill://poteto-mode/playbooks/opening-a-pr.md` 收尾。遵守用户对提交和发布的授权范围；只改个人目录不走 PR。

拿不准留不留的一律删掉。只保留真正能改变代理决策的文字。直接交代要做什么；只有不解释就会看懵的规则才补理由。语气贴合适用范围。优先指向类型、README、配置文件等结构化的权威来源（`skill://principle-encode-lessons-in-structure`）。用到其他 `skill` 时直接指路过去，别重复抄一遍。反复碰到一套还没收编的常用工作流，就提议新建一个 `skill`。

**Reply：** 这份 `skill` 的摘要、关键设计决策以及校验情况。
