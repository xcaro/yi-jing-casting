import unittest
from dataclasses import FrozenInstanceError

from yi_jing.domain.config import ReportSections


class ReportSectionsTests(unittest.TestCase):
    def test_partial_mapping_inherits_enabled_defaults(self):
        sections = ReportSections.from_mapping({"header": False})
        self.assertFalse(sections.header)
        self.assertTrue(sections.ganzhi)
        self.assertFalse(sections.derived_hexagrams)
        self.assertFalse(sections.casting_statistics)

    def test_value_object_is_immutable_and_validated(self):
        sections = ReportSections()
        with self.assertRaises(FrozenInstanceError):
            sections.header = False
        with self.assertRaisesRegex(ValueError, "true/false"):
            ReportSections(header="false")
        with self.assertRaisesRegex(ValueError, "unknown"):
            ReportSections.from_mapping({"unknown": False})


if __name__ == "__main__":
    unittest.main()
