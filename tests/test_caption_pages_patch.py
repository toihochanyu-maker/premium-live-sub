import pathlib
import tempfile
import subprocess
import unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
class CaptionPagesTests(unittest.TestCase):
    def test_patch(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = pathlib.Path(tmp)/"LiveSub/PiP/SubtitleOverlayView.swift"
            p.parent.mkdir(parents=True)
            p.write_text("import SwiftUI\nText(primaryText)\n")
            subprocess.run(["python3", str(ROOT/"patches/v622-caption-pages.py")], cwd=tmp, check=True)
            s = p.read_text()
            self.assertIn("CTTypesetterSuggestLineBreak", s)
            self.assertIn("guard n > 0 else", s)
            self.assertIn("offset += n", s)
            self.assertIn("pending = value", s)
            self.assertIn("Task.isCancelled", s)
            self.assertNotIn("Text(primaryText)", s)

            self.assertIn("Task.sleep(for: .milliseconds(900))", s)
            self.assertLess(s.index("if let next = pending"), s.index("else if index + 1 < pages.count"))
            self.assertIn("pending = nil; load(next)", s)
            self.assertIn("disablesAnimations = true", s)
