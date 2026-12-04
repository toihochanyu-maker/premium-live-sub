import pathlib
import tempfile
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
class PiPTests(unittest.TestCase):
    def test_containment_patch(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = pathlib.Path(tmp)/'LiveSub/PiP/PiPManager.swift'
            p.parent.mkdir(parents=True)
            p.write_text('import Combine\n    public static let shared = PiPManager()\n        callVC.view.addSubview(host.view)\n    // MARK: - AVPictureInPictureControllerDelegate\n')
            subprocess.run(['python3', str(ROOT/'patches/v618-pip-containment.py')], cwd=tmp, check=True)
            s=p.read_text()
            self.assertLess(s.index('callVC.addChild(host)'), s.index('callVC.view.addSubview(host.view)'))
            self.assertLess(s.index('callVC.view.addSubview(host.view)'), s.index('host.didMove(toParent: callVC)'))
            self.assertIn('failedToStartPictureInPictureWithError', s)
