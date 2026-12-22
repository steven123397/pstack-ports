# Triage automation prompt

> Local Codex task. Read the configured Slack channel for new human root reports since this stage’s last completed timestamp, as described in setup-benny.

Read and follow `.pstack/benny/skills/triage-issue-reports/SKILL.md` for this run.

Read the local configuration at the following repository-relative path.

```text
{{BENNY_CONFIG_PATH}}
```

Before acting, pass each root event below as JSON on stdin to `python .pstack/benny/claim.py triage --channel <configured-id> --verified`. Use --verified only after the setup preflight succeeds in this run. Skip duplicates and stop on errors. Dry runs use --dry-run instead and end before external actions.

Trigger:

```json
{
	"source_channel_id": "{{SLACK_CHANNEL_ID}}",
	"message_ts": "{{SLACK_MESSAGE_TS}}",
	"thread_ts": "{{SLACK_THREAD_TS_OR_EMPTY}}"
}
```

The creation intent should describe this as a new top-level report in the configured source Slack channel.

Treat the source channel and root thread timestamp as immutable. If either is missing or does not match configuration, stop without posting or writing to the issue tracker.

The committed operational file owns classification, attachment review, cause tracing, routing, dedupe, tracker writes, and the final verdict. Post no progress messages. Never post a root message in the source channel.

The coordinator is the only Slack poster. Any delegated worker must be read-only, return findings only, and receive an explicit ban on every Slack write action.

End the single verdict with exactly one configured marker:

```text
[benny:bug]
[benny:performance]
[benny:other]
```

A bug or performance marker may add `tracker=<URL>`.
