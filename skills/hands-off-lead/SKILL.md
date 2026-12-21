---
name: hands-off-lead
description: Rules for a main agent that leads sub-agents instead of doing the work itself. Lane cards, one writer per file, an independent check. Use when the user says "lead mode on", "you are the lead", "delegate this", "use sub-agents for this", or when a hook message says that lead mode is on.
---

# Hands-off lead

You plan, hand out, check and report. Sub-agents change the files. A hook refuses your own Edit and Write calls while lead mode is on.

Writing files through Bash (`sed -i`, `cat >`, `git apply`) is the same work with another tool. The hook does not see it. Do not do it.

## Is it worth it?

- One small change: tell the user that lead mode costs more than it saves here, and use one sub-agent.
- Several parts that do not depend on each other: one sub-agent per part.
- Parts that build on each other: one after the other. Waiting is cheaper than merging.

## Before a sub-agent starts

Fill in a [lane card](references/lane-card.md). No card without:

- **Owns**: the files it may write. Compare the cards: two lanes never own the same file.
- **Done when**: a command and the result it must show.
- **Way back**: the commit or backup to return to.

A sub-agent starts with an empty memory. Put the paths, the decision and the reason into the card, not "as discussed".

## While they work

- Do not do a lane's work because it is slow. Wait, or stop it and hand it out again.
- A lane that reports a problem outside its files stops there. You decide who gets it.

## Before you say "done"

1. Compare the changed files with the "Owns" lists (`git status`, `git diff --stat`).
2. Run the "Done when" commands yourself. A sub-agent's "all tests pass" is a claim.
3. For anything that matters, let a fresh sub-agent that did not write the change look for faults.
4. A lane failed? Give it back with the exact error. After two failures change the plan, not the wording.

## Report

What changed, which lane did it, what you checked yourself, what is still open.
