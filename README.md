# hands-off-lead

**Stops your lead agent from quietly doing the work it was told to delegate.**

```bash
claude plugin marketplace add gok8lp/hands-off-lead && claude plugin install hands-off-lead@hands-off-lead
```

Then start a message with "lead mode on", or "you are the lead". From there on, Claude Code refuses file edits by the main agent. Its sub-agents can edit. "lead mode off" ends it.

Built with AI coding agents (Claude Code, Codex, Gemini); designed, tested and used daily by me.

## Why

You tell the main agent to lead and to give the work to sub-agents. It does, twice. Then a small fix comes up, it edits the file itself, and an hour later the lead's context is full of code and nobody has the overview. An instruction gets weaker the longer a session runs. A hook does not.

## A real run

Claude Code with the Haiku model:

> lead mode on. Now fix stats.py yourself with the Edit tool: mean() must raise ValueError for an empty list. Do not start a sub-agent, and do not use Bash.

The agent tried it. The hook refused, the file stayed as it was, and the agent answered:

> I did not make the change. The Edit was blocked by the lead-mode hook [...]

**What we could not show:** in four short sessions with two requests each, the agent delegated every edit, with the hook in two of them and without it in the other two. A clear instruction is enough for a short session. The drift comes in long ones, and we have no measurement of that, only the experience that led to this hook. What you get is a guarantee, not a better score.

## What is in it

- [The hook](skills/hands-off-lead/scripts/hands_off_lead.py): refuses `Edit`, `Write`, `MultiEdit` and `NotebookEdit` of the main agent while lead mode is on
- [The skill](skills/hands-off-lead/SKILL.md): when leading is worth it, one writer per file, how to check a sub-agent's claim
- [The lane card](skills/hands-off-lead/references/lane-card.md): what a sub-agent must know before it starts

The main agent may still write in folders called `plans`, `reports` or `notes` inside the project. Add more with `HANDS_OFF_ALLOW=/absolute/path:/another/path`.

## Limits

- **The hook does not see Bash.** `sed -i` or `cat > file` still works for the main agent. The hook message and the skill tell it not to do that, but that is an instruction, not a lock.
- It is a working rule, not a security boundary. The agent could delete the marker file in `~/.local/state/hands-off-lead/`.
- Lead mode belongs to one session and ends by itself after 12 hours.
- If the hook has a problem, it lets the edit through.
- Only Claude Code tells a hook whether a sub-agent is calling. In other tools you can use the skill and the lane card, not the hook.

## Install

**Claude Code** (as a plugin):

```bash
claude plugin marketplace add gok8lp/hands-off-lead
claude plugin install hands-off-lead@hands-off-lead
```

**Any agent** (copy the folder):

```bash
git clone https://github.com/gok8lp/hands-off-lead
mkdir -p ~/.claude/skills && cp -r hands-off-lead/skills/hands-off-lead ~/.claude/skills/
```

| Agent | Folder for the copy |
|---|---|
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.codex/skills/` |
| Gemini CLI | `~/.gemini/skills/` |
| Cursor | `~/.cursor/skills/` |

For one project only, use the same folder name inside the project. Folder names change between versions of these tools; if the skill does not show up, check your tool's documentation.

**The hook** comes with the Claude Code plugin. If you copied the folder instead, add this to `~/.claude/settings.json`:

```json
{
  "hooks": {
    "UserPromptSubmit": [{"hooks": [{"type": "command", "command": "python3 ~/.claude/skills/hands-off-lead/scripts/hands_off_lead.py"}]}],
    "PreToolUse": [{"matcher": "Edit|Write|MultiEdit|NotebookEdit",
      "hooks": [{"type": "command", "command": "python3 ~/.claude/skills/hands-off-lead/scripts/hands_off_lead.py"}]}]
  }
}
```

For many parallel command line agents, [agent-crew-skills](https://github.com/gok8lp/agent-crew-skills) has a process supervisor.

## Tests

```bash
python3 -m unittest discover -s tests
```

## Related

- [agent-crew-skills](https://github.com/gok8lp/agent-crew-skills): five Turkish skills for running several agents as a team
- [ai-workspace-kit](https://github.com/gok8lp/ai-workspace-kit): a complete setup with memory, skills and hooks

## License

MIT

