"""Runs the hook script with the events a client sends."""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/hands-off-lead/scripts/hands_off_lead.py"


class HookTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.project = self.dir / "notes" / "project"          # the project itself sits in a folder called notes
        self.project.mkdir(parents=True)
        self.env = {"PATH": os.environ["PATH"], "HOME": str(self.dir), "XDG_STATE_HOME": str(self.dir / "state")}

    def send(self, **event):
        event = {"session_id": "s1", "cwd": str(self.project), **event}
        p = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(event), env=self.env,
                           capture_output=True, text=True, timeout=10)
        self.assertEqual(p.returncode, 0)
        return p.stdout

    def prompt(self, text, **kw):
        return self.send(hook_event_name="UserPromptSubmit", prompt=text, **kw)

    def refused(self, path, **kw):
        out = self.send(hook_event_name="PreToolUse", tool_name="Write", tool_input={"file_path": str(path)}, **kw)
        return bool(out) and json.loads(out)["hookSpecificOutput"]["permissionDecision"] == "deny"

    def test_off_by_default(self):
        self.assertFalse(self.refused("app.py"))

    def test_lead_cannot_edit_but_sub_agents_can(self):
        self.assertIn("LEAD MODE ON", self.prompt("You are the lead. Build the login page."))
        self.assertTrue(self.refused("app.py"))
        self.assertTrue(self.refused(self.project / "app.py"))
        self.assertFalse(self.refused("app.py", agent_id="a1"))
        self.assertFalse(self.refused("app.py", session_id="another"))

    def test_user_turns_it_off(self):
        self.prompt("lead mode on")
        self.assertIn("LEAD MODE OFF", self.prompt("ok, lead mode off please"))
        self.assertFalse(self.refused("app.py"))

    def test_normal_messages_do_not_turn_it_on(self):
        for text in ("this will lead to errors", "add a lead form to the page", "who is the team lead?"):
            self.assertEqual(self.prompt(text), "", text)
        self.assertFalse(self.refused("app.py"))

    def test_allowed_folders(self):
        self.prompt("lead mode on")
        self.assertFalse(self.refused("plans/today.md"))
        self.assertFalse(self.refused("docs/reports/a.md"))
        self.assertTrue(self.refused("plans/../app.py"))
        self.assertTrue(self.refused("reports.py"))
        self.assertTrue(self.refused(self.dir / "elsewhere/plans/x.md"))
        self.env["HANDS_OFF_ALLOW"] = str(self.dir / "elsewhere")
        self.assertFalse(self.refused(self.dir / "elsewhere/plans/x.md"))

    def test_link_out_of_an_allowed_folder(self):
        self.prompt("lead mode on")
        (self.project / "plans").symlink_to(self.project / "src")
        self.assertTrue(self.refused("plans/app.py"))

    def test_ends_after_twelve_hours(self):
        self.prompt("lead mode on")
        old = time.time() - 13 * 3600
        for f in (self.dir / "state/hands-off-lead").iterdir():
            os.utime(f, (old, old))
        self.assertFalse(self.refused("app.py"))

    def test_garbage_lets_the_edit_through(self):
        p = subprocess.run([sys.executable, str(SCRIPT)], input="not json", env=self.env, capture_output=True, text=True)
        self.assertEqual((p.returncode, p.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()
