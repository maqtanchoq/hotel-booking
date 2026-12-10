import unittest

from labs.p12c_versions import compare


class VersionVectorTest(unittest.TestCase):
    def test_equal_and_ordered(self):
        self.assertEqual("equal", compare({"a": 0}, {}))
        self.assertEqual("before", compare({"a": 1}, {"a": 2, "b": 1}))
        self.assertEqual("after", compare({"a": 2, "b": 1}, {"a": 1}))

    def test_concurrent_edits(self):
        self.assertEqual("conflict", compare({"a": 2, "b": 1}, {"a": 1, "b": 2}))
