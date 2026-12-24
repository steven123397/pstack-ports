### Perf issue

**实测数据归你把关。负责规划、审查并核验所有数字。** 每一次优化都必须绑定实测数据，别光看源码脑补性能。

1. 在匹配的真实运行端抓一份基线 trace：优先用项目验证 Skill 实操，否则 Web 用 `eval` 工具的 `browser`，桌面和 IDE 用 `computer`，交互终端用真实 PTY（见 `skill://poteto-mode:raw` 铁律）。非交互 CLI 直接用真实命令和运行时采样器。先读 `skill://benchmark-checklist:raw`，基线和之后的每一次测数全部过一遍清单，核对实际工作量与错误数。
2. 顺着代码追踪，让优化假设落到实处。没真跑过之前，别凭感觉宣称已经到了性能上限。
   按代价从低到高，依次尝试下面七条性能口诀：
   1. 干脆别做。与其把没人用结果的工作变快，不如直接停掉不做。
   2. 做一次，别重复做。
   3. 少做一点。
   4. 晚点再做。
   5. 趁用户没在等的时候做。
   6. 并行做。
   7. 换更省开销的做法。

   前面哪一条已经达标，就在那里停手。
3. 基于 trace 规划修复。如果改动跨越函数边界，先走 `skill://architect`。把实现派给子代理：用 `task`，设置 `agent: "poteto-agent"`，从 `skill://poteto-mode:raw` Subagents 一节的 `perf-issue` 行取模型（默认 `openai-codex/gpt-6.3-astra:medium`，常驻规则 `rules/pstack-models.md` 逐行覆盖），按活定档并传精确 `model`，不叠加 `effort`。遵守工人首行和入口全文要求。亲自审查 `diff`，再抓一份修复后的 trace。遵循 `skill://principle-sequence-verifiable-units`，每试完一个改动先验证，再试下一个。
4. 解析并对比前后产物（把 JSON 导进 sqlite 或做 diff）。报「结论未定（inconclusive）」或测错了端，一律不算通过，必须标出来。
5. 把实测对比数据写进 PR 描述。
6. 收尾执行 **Opening a PR**（`skill://poteto-mode/playbooks/opening-a-pr.md`），遵守用户对提交和发布的授权范围。

如果是围绕某个指标做持续多轮迭代优化，而不是一次性修掉单个慢点，改走 `Hillclimb` playbook（`skill://poteto-mode/playbooks/hillclimb.md`）。

**Reply：** 基线数字、修复后数字、变化幅度（delta）以及产物路径。
