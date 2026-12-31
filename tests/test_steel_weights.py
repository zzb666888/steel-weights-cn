import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from steel_weights import (
    bolt_assembly_weight,
    checkered_plate_weight,
    h_section_by_name,
    h_section_weight,
    main,
    plate_weight,
)


class TestHSection(unittest.TestCase):
    def test_hw200_matches_table(self):
        # GB/T 11263 HW200x200x8x12 表列 49.9 kg/m
        self.assertAlmostEqual(h_section_weight(200, 200, 8, 12, 13), 49.9, delta=0.15)

    def test_by_name_and_length(self):
        self.assertAlmostEqual(h_section_by_name("HW200x200", 6), 49.9 * 6)
        self.assertAlmostEqual(h_section_by_name("hw200x200"), 49.9)

    def test_unknown_spec(self):
        with self.assertRaises(ValueError):
            h_section_by_name("HW999x999")

    def test_bad_flange(self):
        with self.assertRaises(ValueError):
            h_section_weight(100, 100, 6, 60)


class TestPlate(unittest.TestCase):
    def test_plate(self):
        # 1m x 1m x 10mm = 78.5 kg
        self.assertAlmostEqual(plate_weight(1, 1, 10), 78.5)
        self.assertAlmostEqual(plate_weight(2, 1, 10, count=3), 78.5 * 6)


class TestCheckered(unittest.TestCase):
    def test_table_values(self):
        self.assertAlmostEqual(checkered_plate_weight(5), 42.3)
        self.assertAlmostEqual(checkered_plate_weight(5, 2, "扁豆形"), 81.0)

    def test_unknown_thickness(self):
        with self.assertRaises(ValueError):
            checkered_plate_weight(9)


class TestBolt(unittest.TestCase):
    def test_reasonable_and_monotonic(self):
        w16 = bolt_assembly_weight(16, 60)
        w20 = bolt_assembly_weight(20, 60)
        w30 = bolt_assembly_weight(30, 100)
        self.assertTrue(0.2 < w16 < 0.6)
        self.assertLess(w16, w20)
        self.assertLess(w20, w30)
        self.assertAlmostEqual(bolt_assembly_weight(20, 60, count=10), w20 * 10)

    def test_unknown_diameter(self):
        with self.assertRaises(ValueError):
            bolt_assembly_weight(18, 60)


class TestCli(unittest.TestCase):
    def test_cli_ok(self):
        self.assertEqual(main(["h", "HW200x200"]), 0)
        self.assertEqual(main(["plate", "1", "1", "10"]), 0)
        self.assertEqual(main(["bolt", "20", "60"]), 0)

    def test_cli_error(self):
        self.assertEqual(main(["h", "HW999x999"]), 2)


if __name__ == "__main__":
    unittest.main()
