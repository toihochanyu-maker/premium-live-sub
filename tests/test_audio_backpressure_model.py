import unittest
from collections import deque

class BackpressureModelTests(unittest.TestCase):
    def test_hour_overload(self):
        queue = deque()
        dropped = consumed = 0
        for tick in range(360000):
            if len(queue) < 8:
                queue.append(tick)
            else:
                dropped += 1
            if tick % 3 == 0 and queue:
                queue.popleft()
                consumed += 1
            self.assertLessEqual(len(queue), 8)
        self.assertEqual(dropped + consumed + len(queue), 360000)
        self.assertGreater(dropped, 0)
    def test_resume_after_stall(self):
        queue = deque(range(8))
        for _ in range(8):
            queue.popleft()
        queue.append(100)
        self.assertEqual(queue.popleft(), 100)

if __name__ == '__main__':
    unittest.main()
