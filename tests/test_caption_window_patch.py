import pathlib
import tempfile
import subprocess
import unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
class CaptionWindowTests(unittest.TestCase):
    def test_presentation_patch(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = pathlib.Path(tmp)/"LiveSub/PiP/SubtitleOverlayView.swift"
            p.parent.mkdir(parents=True)
            p.write_text("    public var body: some View {\nText(primaryText)\n.truncationMode(.head)\n.minimumScaleFactor(0.85)\n.transaction { $0.animation = nil }\n}")
            subprocess.run(["python3", str(ROOT/"patches/v621-caption-window.py")], cwd=tmp, check=True)
            s = p.read_text()
            self.assertIn("Text(verbatim: captionWindow)", s)
            self.assertIn("joined(separator: \"\\n\")", s)
            self.assertIn("disablesAnimations = true", s)
            self.assertNotIn(".truncationMode(.head)", s)
