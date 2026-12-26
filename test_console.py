from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from console import inventory, render


class InventoryTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.skill = self.root / "format"
        self.skill.mkdir()
        (self.skill / "SKILL.md").write_text(
            "---\nname: Format\ndescription: >\n  Convert\n  <b>notes</b>\nlines: 99\n---\nHidden body\n")

    def test_metadata_only(self):
        rows = inventory([self.root])
        self.assertEqual(rows[0]["lines"], 8)
        self.assertEqual(rows[0]["description"], "Convert <b>notes</b>")
        self.assertNotIn("Hidden body", render(rows))
        self.assertIn("&lt;b&gt;", render(rows))

    def test_links_and_dangling_targets(self):
        (self.root / "alias").symlink_to(self.skill)
        (self.root / "gone").symlink_to(self.root / "missing")
        self.assertEqual([r["status"] for r in inventory([self.root])], ["linked", "local", "broken"])

    def test_fallback(self):
        (self.skill / "SKILL.md").write_text("# Format")
        self.assertEqual(inventory([self.root])[0]["name"], "format")
