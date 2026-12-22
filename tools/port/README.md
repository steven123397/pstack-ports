# Codex 移植检查

在独立的 `codex` 工作树根目录运行。使用 Git 和 Python 3.11 标准库，不需要安装插件或访问网络。

```sh
python -X utf8 tools/port/check.py
python -X utf8 tools/port/check.py --all
python -X utf8 tools/port/check.py --inventory
python -m unittest discover -s tools/port -v
```

默认显示清单统计和新增问题。缺文件、断链或新增平台依赖时退出码为 1。缺文件的行号 1 表示目标文件入口，引用方另报真实行号。`--all` 还会列出原文已有的命中，按“源文件、规则、内容”匹配并计数，移动行号不重复报错。原有命中仍需在对应阶段逐条复核。

`--inventory` 直接输出逐文件 JSON，含分组、状态、源路径、目标路径、原因。基线取自完整历史的 `7575eff`，固定校验树 ID。同一仓库存在中文源提交时额外核对中文树。当前内容取自磁盘，包括未跟踪且未忽略的文件，排除根目录维护工具 `tools/`。文本比较忽略 CRLF 差异，脚本实际换行另用 `git ls-files --eol` 检查。

- `keep` 和 `rewrite` 表示原样和改写。迁移时在 check.py 的 MOVES 登记目标和原因，得到 `move+keep` 或 `move+rewrite`。明确不支持的目标设为 None 并填写原因。未登记的丢失项为 `missing`。
- 新文件默认 `added`。生成文件在 GENERATED 登记来源。维护工具不进入插件包。
- `guide` 和 `runtime` 按文件位置区分，前者包含上游历史说明，后者优先排查。静态规则仅提示候选，不能证明指令实际执行。检查普通 Markdown 相对链接、技能 URI 和常见脚本路径，不检查远端 URL、页内锚点、动态拼接路径或脚本运行结果。
- 两份维护文档 `docs/codex-adaptation-plan.md` 与 `docs/codex-platform-notes.md` 会讨论旧平台指令，只检查引用，不将文中出现的旧指令作为新增依赖。

## P1 插件检查

从分支根目录执行 `python -X utf8 tools/port/policies.py --check` 检查显式调用策略。省略 `--check` 可补齐缺失文件、清理内容完全匹配生成模板的失效文件。遇到手工配置会保留原文件并报错。两个插件清单的名称、版本与许可证应同时更新。

在独立 CODEX_HOME 中按根 README 安装，检查安装目录包含 `worker.md`、24 条原则和 59 份策略，无 Git 元数据、依赖目录或日志。安装后启动新会话，检查普通请求只发现 setup-pstack，显式调用可读取其他技能。卸载后确认对应版本缓存消失。

## P3 本地复验

运行 `python -X utf8 -m unittest discover -s tools/port`。工作树测试使用临时仓库、离线模式及 Git Bash 或 Bash。核对 24 条原则时仅允许 P1 已迁移到调用策略的 frontmatter 字段和 P4 的 worker 术语调整。

在独立临时目录复制 `plugins/pstack/skills/statechart`，将测试依赖 fast-check 4.5.3 装在副本的上级。设置 TLA2TOOLS 指向版本 1.7.4 的 tla2tools.jar。以下命令在副本的 scripts 目录执行，Windows 需要 Node 22.18 至 22.x 或 23.6 及以上。Windows 无法直接启动带 shebang 的 java.ts，使用 Bun 把回放工具编译到临时目录，再用环境变量指定它。回放只检验既有 TLC 输出到图和报告的转换。

```powershell
node --test test/chart.test.ts test/config-fuzz.test.ts test/messages.test.ts test/pipeline.test.ts test/lean-deps.test.ts test/lean-view.test.ts test/lean-steps.test.ts
$env:STATECHART_TEST_JAVA = Join-Path $PWD "replay.exe"
bun build --compile test/java.ts --outfile $env:STATECHART_TEST_JAVA
node --test --test-name-pattern="writes the committed chart and report from TLC" test/cli.test.ts
node statechart.ts test/corpus/Counter/Counter.tla --out "counter output"
```

在插件的 `skills/poteto-mode/scripts` 中运行 `bun test watch-pr` 与 `bun watch-pr/watch-pr --help`。将 CODEX_HOME 指向测试目录即可隔离缓存。依赖按 package.json 和 bun.lock 的内容分目录，预装完成后才发布给其他进程使用。

## 发布前检查

- `python -X utf8 tools/port/check.py --all` 同时检查相对链接和 Markdown 标题锚点，支持常见的 ATX 标题与重名后缀。
- `python -X utf8 tools/port/check.py --compare main:pstack-zh` 比较固定中文基线、指定的新中文树和当前 Codex 文件。先在主分支同步中文源，再从这里检查新增、删除、修改和映射目标。review 为 true 的文件有额外本地差异。逐个核对后再更新固定基线并重新生成调用策略。命令只输出 JSON。
- `python -X utf8 tools/port/smoke_install.py` 用临时 CODEX_HOME 和本地市场，从 P6 安装、升级到当前跟踪文件、回退、卸载。需要 Codex CLI 和包含 5868a0c 的完整历史。新插件文件先加入 Git 索引。不会创建远端任务。
