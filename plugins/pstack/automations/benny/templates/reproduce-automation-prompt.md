# Reproduce automation prompt

> Local Codex task. Read the configured Slack channel for new human root reports since this stage’s last completed timestamp, as described in setup-benny.

Read and follow `.pstack/benny/skills/reproduce-and-fix-issues/SKILL.md` for this run.

Read the local configuration at the following repository-relative path.

```text
{{BENNY_CONFIG_PATH}}
```

Before acting, pass each root event below as JSON on stdin to `python .pstack/benny/claim.py reproduce --channel <configured-id> --verified`. Use --verified only after the setup preflight succeeds in this run. Skip duplicates and stop on errors. Dry runs use --dry-run instead and end before external actions.

Trigger:

```json
{
	"source_channel_id": "{{SLACK_CHANNEL_ID}}",
	"message_ts": "{{SLACK_MESSAGE_TS}}",
	"thread_ts": "{{SLACK_THREAD_TS_OR_EMPTY}}"
}
```

The creation intent should describe this as a new top-level report in the configured source Slack channel. It should include the configured repository, default branch, issue tracker, control adapter, feature map, and draft pull request capability.

Treat the source channel and root thread timestamp as immutable. If either is missing or does not match configuration, stop without posting.

Wait for a configured triage marker from the configured triage identity in this exact thread. Proceed only for `[benny:bug]` or `[benny:performance]`.

Require the configured control-adapter skill before attempting a repro. Reproduce the exact discriminating symptom twice through the real UI. Verify existing pull requests or commits without authoring over them. Attempt a bounded fix only after a confirmed repro and the operational file's fix gate.

The coordinator is the only Slack poster. Every child prompt must forbid `SendSlackMessage`, `PostToSlack`, `chat.postMessage`, and all other Slack writes. Children return findings only.

Never post a root message in the source channel.
