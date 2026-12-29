import math
import datetime as dt
import unittest
from showcase import matrix, mono, scheduling, studio, terry


class Audit(unittest.TestCase):
    def test_coverage(self):
        ids = list(matrix.browser_plan())
        self.assertEqual(len(ids), 128)
        self.assertTrue(matrix.verify(ids, zip(ids, [True] * 128)).ok)

    def test_duplicate_hides_missing(self):
        r = matrix.verify(["a", "b"], [("a", True), ("a", True)])
        self.assertEqual((r.missing, r.repeated), (("b",), ("a",)))
        self.assertFalse(r.ok)

    def test_unexpected(self):
        self.assertFalse(matrix.verify([1], [(1, True), (2, True)]).ok)

    def test_truthy(self):
        self.assertFalse(matrix.verify([1], [(1, "false")]).ok)

    def test_empty_plan(self):
        with self.assertRaises(ValueError):
            matrix.verify([], [])

    def test_bad_control(self):
        self.assertFalse(matrix.verify(range(100), [(i, i < 99) for i in range(100)]).ok)


class Schedule(unittest.TestCase):
    def test_hold(self):
        self.assertAlmostEqual(scheduling.gain(442, 429.75), 2.77149, places=4)
        self.assertLess(scheduling.gain(442, 429.75), 5)

    def test_duration(self):
        with self.assertRaises(ValueError):
            scheduling.gain(0, 1)

    def test_longest_first(self):
        jobs = [2, 2, 4]
        for ordered, total in [(False, 6), (True, 4)]:
            plan = scheduling.schedule(jobs, 2, ordered)
            self.assertEqual(sorted(x[0] for x in plan), [0, 1, 2])
            self.assertEqual(max(x[3] for x in plan), total)

    def test_workers(self):
        with self.assertRaises(ValueError):
            scheduling.schedule([1], 0)


class Stereo(unittest.TestCase):
    def test_identical(self):
        self.assertEqual(mono.loss([1], [1]), 0)

    def test_opposite(self):
        self.assertEqual(mono.loss([1], [-1]), math.inf)

    def test_one_sided(self):
        self.assertAlmostEqual(mono.loss([1], [0]), 3.0103, places=4)

    def test_extra(self):
        self.assertEqual(mono.extra(([1], [0]), ([1], [1])), 0)

    def test_silence(self):
        with self.assertRaises(ValueError):
            mono.loss([0], [0])

    def test_unequal(self):
        with self.assertRaises(ValueError):
            mono.loss([1], [1, 2])


class Video(unittest.TestCase):
    def setUp(self):
        self.v = dict(codec_type="video", width=720, height=1280, duration=30,
                      avg_frame_rate="24/1", nb_frames=720, codec_name="h264")
        self.a = dict(codec_type="audio", duration=30, codec_name="aac")

    def errors(self):
        meta = dict(streams=[self.v, self.a], format=dict(duration=30))
        return studio.problems(meta, 30, 720, 1280)

    def test_contract(self):
        self.assertFalse(self.errors())

    def test_missing_audio(self):
        self.a.clear()
        self.assertIn("stream count", self.errors())

    def test_partial_audio(self):
        self.a.update(duration=12)
        self.assertIn("duration", self.errors())

    def test_wrong_size(self):
        self.v.update(height=17)
        self.assertIn("dimensions", self.errors())

    def test_short_video(self):
        self.v.update(nb_frames=711)
        self.assertIn("frame count", self.errors())


class Filter(unittest.TestCase):
    def test_article(self):
        r = {"title":"How to find jobs", "url":"https://example.org/work"}
        self.assertEqual(terry.assess(r, {}, dt.datetime.now(terry.PERTH))["reason"], "article")

    def test_tracking(self):
        self.assertEqual(terry.key("https://example.org/jobs?id=21&utm_source=a"),
                         terry.key("https://example.org/jobs?id=21"))

    def test_job_id(self):
        self.assertNotEqual(terry.key("https://example.org/jobs?id=21"),
                            terry.key("https://example.org/jobs?id=22"))

    def test_unverified(self):
        r = {"title":"Remote AI developer", "url":"https://example.org/work"}
        self.assertEqual(terry.assess(r, {}, dt.datetime.now(terry.PERTH))["decision"], "review")
