import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

class AudioPatchTests(unittest.TestCase):
    def test_patch_python_syntax(self):
        for p in sorted((ROOT / 'patches').glob('v61[4-7]-*.py')):
            with self.subTest(p=p.name):
                compile(p.read_text(), str(p), 'exec')
    def test_bounded_delivery(self):
        s = (ROOT / 'patches/v616-bounded-audio.py').read_text()
        self.assertIn('DispatchSemaphore(value: 8)', s)
        self.assertIn('defer { slots.signal() }', s)
        self.assertIn('deliverySlots.wait(timeout: .now())', s)
    def test_rotation_generation(self):
        s = (ROOT / 'patches/v614-asr-rotation.py').read_text()
        self.assertIn('streamGeneration == generation', s)
        self.assertIn('streamGeneration += 1', s)

if __name__ == '__main__':
    unittest.main()
