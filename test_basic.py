"""
Basic tests for Arabic Calligraphy Extractor
"""

import unittest
import sys
import os

# Add module path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from quran_validator import QuranValidator
from utils import validate_model_name, validate_api_key


class TestQuranValidator(unittest.TestCase):
    """QuranValidator tests."""

    def setUp(self):
        """Test setup."""
        self.validator = QuranValidator()

    def test_validate_surah_number(self):
        """Surah number validation test."""
        self.assertTrue(self.validator.validate_surah_number(1))
        self.assertTrue(self.validator.validate_surah_number(114))
        self.assertFalse(self.validator.validate_surah_number(0))
        self.assertFalse(self.validator.validate_surah_number(115))

    def test_get_surah_info(self):
        """Surah info test."""
        info = self.validator.get_surah_info(1)
        self.assertIsNotNone(info)
        self.assertEqual(info['name'], 'Fatiha')
        self.assertEqual(info['verses'], 7)

    def test_parse_surah_name(self):
        """Surah name parse test."""
        self.assertEqual(self.validator.parse_surah_name('Fatiha'), 1)
        self.assertEqual(self.validator.parse_surah_name('Bakara'), 2)
        self.assertIsNone(self.validator.parse_surah_name('InvalidSurah'))

    def test_validate_verse_number(self):
        """Verse number validation test."""
        self.assertTrue(self.validator.validate_verse_number(1, 1))
        self.assertTrue(self.validator.validate_verse_number(1, 7))
        self.assertFalse(self.validator.validate_verse_number(1, 8))


class TestUtils(unittest.TestCase):
    """Utility function tests."""

    def test_validate_model_name(self):
        """Model name validation test."""
        self.assertTrue(validate_model_name('claude-sonnet-4-20250514'))
        self.assertTrue(validate_model_name('claude-opus-4-20250514'))
        self.assertFalse(validate_model_name('invalid-model'))

    def test_validate_api_key(self):
        """API key validation test."""
        self.assertTrue(validate_api_key('sk-ant-api03-1234567890abcdef'))
        self.assertFalse(validate_api_key('invalid-key'))
        self.assertFalse(validate_api_key(''))
        self.assertFalse(validate_api_key(None))


if __name__ == '__main__':
    unittest.main()
