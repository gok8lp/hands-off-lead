"""Checks that the skill can be installed and read: frontmatter, links, plugin files."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = next((ROOT / "skills").glob("*/SKILL.md"))


class SkillTest(unittest.TestCase):
    def setUp(self):
        self.text = SKILL.read_text(encoding="utf-8")
        head = re.match(r"---\n(.*?)\n---\n", self.text, re.S)
        self.assertIsNotNone(head, "SKILL.md must start with frontmatter")
        self.meta = dict(line.split(": ", 1) for line in head[1].splitlines())

    def test_frontmatter(self):
        self.assertEqual(self.meta["name"], SKILL.parent.name)
        self.assertRegex(self.meta["name"], r"^[a-z0-9-]{1,64}$")
        self.assertIn("Use when", self.meta["description"])
        self.assertLessEqual(len(self.meta["description"]), 1024)

    def test_short_enough_to_load(self):
        self.assertLess(len(self.text.splitlines()), 200)

    def test_linked_files_exist(self):
        for doc in [ROOT / "README.md", *ROOT.glob("skills/**/*.md")]:
            for link in re.findall(r"\]\((?!https?:|#)([^)#]+)", doc.read_text(encoding="utf-8")):
                self.assertTrue((doc.parent / link).exists(), f"{doc.name}: {link}")

    def test_plugin_files(self):
        plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["name"], self.meta["name"])
        self.assertEqual(market["plugins"][0]["name"], self.meta["name"])


if __name__ == "__main__":
    unittest.main()
