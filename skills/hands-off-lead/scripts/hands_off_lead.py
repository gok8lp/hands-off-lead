#!/usr/bin/env python3
"""Claude Code hook: while lead mode is on, the main agent cannot edit files; its sub-agents can.

UserPromptSubmit  "lead mode on" / "you are the lead" turns it on for this session, "lead mode off" turns it off.
PreToolUse        refuses Edit, Write, MultiEdit and NotebookEdit of the main agent outside the allowed folders.

Allowed folders: any folder named plans, reports or notes, plus HANDS_OFF_ALLOW (absolute paths, separated by ":").
Lead mode ends by itself after 12 hours. Any problem inside the hook lets the edit through.
"""
import json
import os
import re
import sys
import time
from pathlib import Path

STATE = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "hands-off-lead"
LASTS = 12 * 3600
OFF = re.compile(r"\blead mode off\b", re.I)
ON = re.compile(r"\blead mode on\b|\byou(?: are|.re) the (?:team )?lead\b|\bact as (?:the |my )?(?:team )?lead\b", re.I)
ALLOWED_NAMES = {"plans", "reports", "notes"}


def flag(session):
    return STATE / (re.sub(r"[^A-Za-z0-9_-]", "", session or "none") + ".on")


def is_on(session):
    try:
        return time.time() - flag(session).stat().st_mtime < LASTS
    except OSError:
        return False


def on_prompt(event):
    prompt, f = event.get("prompt") or "", flag(event.get("session_id"))
    if OFF.search(prompt):
        f.unlink(missing_ok=True)
        print("LEAD MODE OFF: you can edit files yourself again.")
    elif ON.search(prompt):
        STATE.mkdir(parents=True, exist_ok=True)
        f.touch()
        print("LEAD MODE ON: give every file change to a sub-agent, with a lane card (skill hands-off-lead). "
              "You plan, check and report. Your own edits outside plans/, reports/ and notes/ are refused. "
              "Do not write files through Bash either; the hook cannot see that. Only the user turns this off.")


def is_allowed(path, cwd):
    full = Path(os.path.realpath(os.path.join(cwd or ".", path)))     # resolves ".." and links first
    extra = [Path(os.path.realpath(p)) for p in os.environ.get("HANDS_OFF_ALLOW", "").split(":") if p]
    if any(full.is_relative_to(p) for p in extra):
        return True
    root = Path(os.path.realpath(cwd or "."))
    # Only folders inside the project count, so a project that itself lives in ".../notes/" is not open.
    return full.is_relative_to(root) and bool(ALLOWED_NAMES & set(full.relative_to(root).parts[:-1]))


def on_tool(event):
    if event.get("agent_id") or not is_on(event.get("session_id")):   # agent_id is set for sub-agents only
        return
    tool = event.get("tool_input") or {}
    path = tool.get("file_path") or tool.get("notebook_path") or ""
    if is_allowed(path, event.get("cwd")):
        return
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse", "permissionDecision": "deny",
        "permissionDecisionReason": f"Lead mode is on, so the main agent does not edit {path}. Give this change to a "
                                    "sub-agent with a lane card. The user can say 'lead mode off'."}}))


def main():
    try:
        event = json.load(sys.stdin)
        {"UserPromptSubmit": on_prompt, "PreToolUse": on_tool}.get(event.get("hook_event_name"), lambda e: None)(event)
    except Exception as e:
        print(f"hands-off-lead: {type(e).__name__}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
