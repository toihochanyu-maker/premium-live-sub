import pathlib
import subprocess
import sys
import tempfile
import unittest

PATCH = pathlib.Path(__file__).resolve().parents[1] / "patches/v622-stable-segments.py"

class StablePatchTests(unittest.TestCase):
    def apply(self, source):
        with tempfile.TemporaryDirectory() as directory:
            target = pathlib.Path(directory) / "LiveSub/Speech/SpeechRecognizer.swift"
            target.parent.mkdir(parents=True)
            target.write_text(source)
            result = subprocess.run([sys.executable, str(PATCH)], cwd=directory, capture_output=True, text=True)
            return result.returncode, target.read_text()

    def test_preserves_partial_callback(self):
        code, output = self.apply("let text = result.bestTranscription.formattedString\nonText(text)\n")
        self.assertEqual(code, 0)
        self.assertIn("onText(text)", output)
        self.assertIn(">= 0.7", output)
        self.assertIn("substringRange.location", output)
        self.assertNotIn("result.isFinal", output)

    def test_missing_anchor_fails_closed(self):
        source = "unrelated source"
        code, output = self.apply(source)
        self.assertNotEqual(code, 0)
        self.assertEqual(output, source)

    def test_duplicate_anchor_fails_closed(self):
        source = "let text = result.bestTranscription.formattedString\n" * 2
        code, output = self.apply(source)
        self.assertNotEqual(code, 0)
        self.assertEqual(output, source)

if __name__ == "__main__":
    unittest.main()
