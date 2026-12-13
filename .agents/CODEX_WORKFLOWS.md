# Using Codex with these dotfiles

Describe the result you want and what would convince you it works. For example, “Fix the installer so it preserves an existing config. Verify by installing over a sample file in a disposable home directory.” Specify a commit or pull request when that is part of the deliverable.

For an English feature specification, you can discuss the idea in Japanese or invoke `$sdd-spec`. The skill follows the target project's spec conventions.

Projects using the spec-workflow MCP server can enable the shared definition in their trusted project configuration or for one CLI session:

```sh
codex -c 'mcp_servers.spec-workflow.enabled=true'
```

For shell commands that reach permission review, the local hook denies requests matching its destructive, publication, and public-exposure patterns. Other requests continue through the configured Codex approval reviewer.
