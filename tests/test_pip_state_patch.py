import pathlib
import tempfile
import subprocess
import unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
class PiPStateTests(unittest.TestCase):
    def test_confirmed_start(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = pathlib.Path(tmp)/"LiveSub/PiP/PiPManager.swift"
            p.parent.mkdir(parents=True)
            p.write_text("    public func pictureInPictureControllerWillStartPictureInPicture(_ controller: AVPictureInPictureController) {}")
            subprocess.run(["python3", str(ROOT/"patches/v619-pip-state.py")], cwd=tmp, check=True)
            self.assertIn("pictureInPictureControllerDidStartPictureInPicture(", p.read_text())
            self.assertNotIn("pictureInPictureControllerWillStartPictureInPicture(", p.read_text())
