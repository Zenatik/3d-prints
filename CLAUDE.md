# CLAUDE.md

@AGENTS.md

All project rules live in `AGENTS.md` (shared with other agents). Claude-specific notes:
- Fusion work goes through the Fusion MCP `script` tool. Don't catch exceptions in `run()`, and print the results of the checks.
- After a geometry change, re-run the interference and path checks and log the change in the project's `NOTES.md` before replying.
- Commit only when asked. Commit messages say what changed and why.
