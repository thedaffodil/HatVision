"""
Quran Validator Module for Arabic Calligraphy Extractor
========================================================

This module provides Quran verse validation and reference lookup functionality
for the Arabic Calligraphy Extractor application. It contains:

- Surah (chapter) information with Turkish names and verse counts
- Verse number validation for all 114 surahs
- Common calligraphy verse identification
- Reference formatting utilities
- Contextual information for identified verses

The QuranValidator class serves as a reference database for validating
AI-identified Quranic verses and providing additional contextual information.

Important Note:
    Surah names are stored in TURKISH to match the Turkish output requirements
    of the application. The AI system prompt generates Turkish translations,
    and this validator provides matching Turkish surah names.

Data Coverage:
    - All 114 Surahs of the Quran
    - Accurate verse counts for each surah
    - Common calligraphy verses (Fatiha, Ayat al-Kursi, etc.)

Dependencies:
    - typing: Type hints for better code documentation

Author: HatVision Project
Version: 1.0.0
"""

from typing import Optional, Dict, Any


class QuranValidator:
    """
    A class for validating Quran verses and providing reference information.

    This class provides comprehensive validation and lookup services for
    Quranic verse references. It can validate surah and verse numbers,
    identify commonly used calligraphy verses, and format references
    according to Turkish naming conventions.

    The validator contains complete data for all 114 surahs of the Quran,
    including Turkish names and exact verse counts.

    Class Attributes:
        SURAH_INFO (Dict[int, Dict]): Dictionary mapping surah numbers (1-114)
            to their Turkish names and verse counts.
        COMMON_VERSES (Dict[str, Dict]): Dictionary of verses commonly used
            in Islamic calligraphy art.

    Example:
        >>> validator = QuranValidator()
        >>> # Validate a verse reference
        >>> if validator.validate_verse_number(2, 255):
        ...     print("Ayat al-Kursi is valid")
        Ayat al-Kursi is valid

        >>> # Get surah information
        >>> info = validator.get_surah_info(1)
        >>> print(f"Surah {info['name']} has {info['verses']} verses")
        Surah Fatiha has 7 verses

    Note:
        Surah names are in Turkish (e.g., "Bakara" not "Al-Baqarah")
        to match the Turkish output requirements of the analysis system.
    """

    # =========================================================================
    # SURAH INFORMATION DATABASE
    # =========================================================================
    # Complete list of all 114 surahs with Turkish names and verse counts.
    # This data is essential for validating AI-identified verse references.
    #
    # Structure: surah_number -> {"name": Turkish name, "verses": total verse count}
    #
    # NOTE: Names are in TURKISH for output consistency with the AI analysis system.
    # =========================================================================

    SURAH_INFO = {
        # Juz 1: Al-Fatiha to Al-Baqarah (1-141)
        1: {"name": "Fatiha", "verses": 7},          # The Opening - Most recited surah
        2: {"name": "Bakara", "verses": 286},        # The Cow - Longest surah

        # Juz 3-4: Al-Imran and An-Nisa
        3: {"name": "Âl-i İmran", "verses": 200},    # Family of Imran
        4: {"name": "Nisa", "verses": 176},          # The Women

        # Juz 6-7: Al-Ma'idah and Al-An'am
        5: {"name": "Maide", "verses": 120},         # The Table Spread
        6: {"name": "En'am", "verses": 165},         # The Cattle

        # Juz 8-9: Al-A'raf and Al-Anfal
        7: {"name": "A'raf", "verses": 206},         # The Heights
        8: {"name": "Enfal", "verses": 75},          # The Spoils of War

        # Juz 10-11: At-Tawbah and Yunus
        9: {"name": "Tevbe", "verses": 129},         # The Repentance (no Basmala)
        10: {"name": "Yunus", "verses": 109},        # Prophet Jonah

        # Juz 11-12: Hud and Yusuf
        11: {"name": "Hud", "verses": 123},          # Prophet Hud
        12: {"name": "Yusuf", "verses": 111},        # Prophet Joseph

        # Juz 13: Ar-Ra'd to Ibrahim
        13: {"name": "Ra'd", "verses": 43},          # The Thunder
        14: {"name": "İbrahim", "verses": 52},       # Prophet Abraham

        # Juz 14: Al-Hijr and An-Nahl
        15: {"name": "Hicr", "verses": 99},          # The Rocky Tract
        16: {"name": "Nahl", "verses": 128},         # The Bee

        # Juz 15: Al-Isra and Al-Kahf
        17: {"name": "İsra", "verses": 111},         # The Night Journey
        18: {"name": "Kehf", "verses": 110},         # The Cave

        # Juz 16: Maryam and Taha
        19: {"name": "Meryem", "verses": 98},        # Mary (mother of Jesus)
        20: {"name": "Taha", "verses": 135},         # Ta-Ha

        # Juz 17: Al-Anbiya and Al-Hajj
        21: {"name": "Enbiya", "verses": 112},       # The Prophets
        22: {"name": "Hac", "verses": 78},           # The Pilgrimage

        # Juz 18: Al-Mu'minun to An-Nur
        23: {"name": "Mü'minun", "verses": 118},     # The Believers
        24: {"name": "Nur", "verses": 64},           # The Light

        # Juz 18-19: Al-Furqan to Ash-Shu'ara
        25: {"name": "Furkan", "verses": 77},        # The Criterion
        26: {"name": "Şuara", "verses": 227},        # The Poets

        # Juz 19-20: An-Naml to Al-Qasas
        27: {"name": "Neml", "verses": 93},          # The Ant
        28: {"name": "Kasas", "verses": 88},         # The Stories

        # Juz 20-21: Al-Ankabut to Ar-Rum
        29: {"name": "Ankebut", "verses": 69},       # The Spider
        30: {"name": "Rum", "verses": 60},           # The Romans

        # Juz 21: Luqman to As-Sajdah
        31: {"name": "Lokman", "verses": 34},        # Luqman the Wise
        32: {"name": "Secde", "verses": 30},         # The Prostration

        # Juz 21-22: Al-Ahzab to Saba
        33: {"name": "Ahzab", "verses": 73},         # The Combined Forces
        34: {"name": "Sebe", "verses": 54},          # Sheba

        # Juz 22: Fatir to Ya-Sin
        35: {"name": "Fatır", "verses": 45},         # The Originator
        36: {"name": "Yasin", "verses": 83},         # Ya-Sin (Heart of Quran)

        # Juz 23: As-Saffat to Sad
        37: {"name": "Saffat", "verses": 182},       # Those Ranged in Ranks
        38: {"name": "Sad", "verses": 88},           # The Letter Sad

        # Juz 23-24: Az-Zumar to Ghafir
        39: {"name": "Zümer", "verses": 75},         # The Groups
        40: {"name": "Mü'min", "verses": 85},        # The Believer

        # Juz 24-25: Fussilat to Ash-Shura
        41: {"name": "Fussilet", "verses": 54},      # Explained in Detail
        42: {"name": "Şura", "verses": 53},          # The Consultation

        # Juz 25: Az-Zukhruf to Ad-Dukhan
        43: {"name": "Zuhruf", "verses": 89},        # The Ornaments of Gold
        44: {"name": "Duhan", "verses": 59},         # The Smoke

        # Juz 25-26: Al-Jathiyah to Al-Ahqaf
        45: {"name": "Casiye", "verses": 37},        # The Crouching
        46: {"name": "Ahkaf", "verses": 35},         # The Wind-Curved Sandhills

        # Juz 26: Muhammad to Al-Fath
        47: {"name": "Muhammed", "verses": 38},      # Prophet Muhammad
        48: {"name": "Fetih", "verses": 29},         # The Victory

        # Juz 26: Al-Hujurat to Qaf
        49: {"name": "Hucurat", "verses": 18},       # The Rooms
        50: {"name": "Kaf", "verses": 45},           # The Letter Qaf

        # Juz 26-27: Adh-Dhariyat to At-Tur
        51: {"name": "Zariyat", "verses": 60},       # The Winnowing Winds
        52: {"name": "Tur", "verses": 49},           # The Mount

        # Juz 27: An-Najm to Al-Qamar
        53: {"name": "Necm", "verses": 62},          # The Star
        54: {"name": "Kamer", "verses": 55},         # The Moon

        # Juz 27: Ar-Rahman to Al-Waqi'ah
        55: {"name": "Rahman", "verses": 78},        # The Most Merciful
        56: {"name": "Vakıa", "verses": 96},         # The Inevitable

        # Juz 27: Al-Hadid to Al-Mujadila
        57: {"name": "Hadid", "verses": 29},         # The Iron
        58: {"name": "Mücadele", "verses": 22},      # The Pleading Woman

        # Juz 28: Al-Hashr to Al-Mumtahanah
        59: {"name": "Haşr", "verses": 24},          # The Exile
        60: {"name": "Mümtehine", "verses": 13},     # She Who is Tested

        # Juz 28: As-Saff to Al-Jumu'ah
        61: {"name": "Saff", "verses": 14},          # The Ranks
        62: {"name": "Cuma", "verses": 11},          # Friday

        # Juz 28: Al-Munafiqun to At-Taghabun
        63: {"name": "Münafikun", "verses": 11},     # The Hypocrites
        64: {"name": "Teğabun", "verses": 18},       # The Mutual Disillusion

        # Juz 28: At-Talaq to At-Tahrim
        65: {"name": "Talak", "verses": 12},         # The Divorce
        66: {"name": "Tahrim", "verses": 12},        # The Prohibition

        # Juz 29: Al-Mulk to Al-Qalam
        67: {"name": "Mülk", "verses": 30},          # The Sovereignty
        68: {"name": "Kalem", "verses": 52},         # The Pen

        # Juz 29: Al-Haqqah to Al-Ma'arij
        69: {"name": "Hakka", "verses": 52},         # The Reality
        70: {"name": "Mearic", "verses": 44},        # The Ascending Stairways

        # Juz 29: Nuh to Al-Jinn
        71: {"name": "Nuh", "verses": 28},           # Prophet Noah
        72: {"name": "Cin", "verses": 28},           # The Jinn

        # Juz 29: Al-Muzzammil to Al-Muddaththir
        73: {"name": "Müzzemmil", "verses": 20},     # The Enshrouded One
        74: {"name": "Müddessir", "verses": 56},     # The Cloaked One

        # Juz 29: Al-Qiyamah to Al-Insan
        75: {"name": "Kıyame", "verses": 40},        # The Resurrection
        76: {"name": "İnsan", "verses": 31},         # Man (The Human)

        # Juz 29: Al-Mursalat to An-Naba
        77: {"name": "Mürselat", "verses": 50},      # Those Sent Forth
        78: {"name": "Nebe", "verses": 40},          # The Tidings

        # Juz 30 (Juz Amma): An-Nazi'at onwards
        79: {"name": "Naziat", "verses": 46},        # Those Who Drag Forth
        80: {"name": "Abese", "verses": 42},         # He Frowned
        81: {"name": "Tekvir", "verses": 29},        # The Overthrowing
        82: {"name": "İnfitar", "verses": 19},       # The Cleaving
        83: {"name": "Mutaffifin", "verses": 36},    # The Defrauding
        84: {"name": "İnşikak", "verses": 25},       # The Sundering
        85: {"name": "Buruc", "verses": 22},         # The Mansions of the Stars
        86: {"name": "Tarık", "verses": 17},         # The Morning Star
        87: {"name": "A'la", "verses": 19},          # The Most High
        88: {"name": "Ğaşiye", "verses": 26},        # The Overwhelming
        89: {"name": "Fecr", "verses": 30},          # The Dawn
        90: {"name": "Beled", "verses": 20},         # The City
        91: {"name": "Şems", "verses": 15},          # The Sun
        92: {"name": "Leyl", "verses": 21},          # The Night
        93: {"name": "Duha", "verses": 11},          # The Morning Hours
        94: {"name": "İnşirah", "verses": 8},        # The Relief
        95: {"name": "Tin", "verses": 8},            # The Fig
        96: {"name": "Alak", "verses": 19},          # The Clot (first revelation)
        97: {"name": "Kadir", "verses": 5},          # The Power (Night of Decree)
        98: {"name": "Beyyine", "verses": 8},        # The Clear Proof
        99: {"name": "Zilzal", "verses": 8},         # The Earthquake
        100: {"name": "Adiyat", "verses": 11},       # The Courser
        101: {"name": "Karia", "verses": 11},        # The Calamity
        102: {"name": "Tekasür", "verses": 8},       # The Rivalry in Worldly Increase
        103: {"name": "Asr", "verses": 3},           # The Declining Day
        104: {"name": "Hümeze", "verses": 9},        # The Traducer
        105: {"name": "Fil", "verses": 5},           # The Elephant
        106: {"name": "Kureyş", "verses": 4},        # Quraysh
        107: {"name": "Maun", "verses": 7},          # The Small Kindnesses
        108: {"name": "Kevser", "verses": 3},        # The Abundance
        109: {"name": "Kafirun", "verses": 6},       # The Disbelievers
        110: {"name": "Nasr", "verses": 3},          # The Divine Support
        111: {"name": "Tebbet", "verses": 5},        # The Palm Fiber
        112: {"name": "İhlas", "verses": 4},         # The Sincerity (Tawhid)
        113: {"name": "Felak", "verses": 5},         # The Daybreak
        114: {"name": "Nas", "verses": 6},           # Mankind (final surah)
    }

    # =========================================================================
    # COMMON CALLIGRAPHY VERSES
    # =========================================================================
    # Verses that are frequently used in Islamic calligraphy art.
    # These are commonly found in mosques, homes, and decorative pieces.
    # =========================================================================

    COMMON_VERSES = {
        # The Basmala - Most common Islamic phrase in calligraphy
        "Basmala": {
            "arabic": "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ",
            "turkish": "Rahman ve Rahim olan Allah'ın adıyla",
            "reference": "Beginning of each surah (except Tawbah)"
        },

        # Surah Al-Fatiha - The Opening Prayer
        "Fatiha": {
            "surah": 1,
            "verses": "1-7",
            "common": True
        },

        # Ayat al-Kursi - The Throne Verse (very popular in calligraphy)
        "Ayat al-Kursi": {
            "surah": 2,
            "verse": 255,
            "common": True
        },

        # Surah Al-Ikhlas - Declaration of God's Oneness
        "Surah Al-Ikhlas": {
            "surah": 112,
            "verses": "1-4",
            "common": True
        },

        # Surah Al-Falaq - Protection from evil
        "Surah Al-Falaq": {
            "surah": 113,
            "verses": "1-5",
            "common": True
        },

        # Surah An-Nas - Protection from mankind's evil
        "Surah An-Nas": {
            "surah": 114,
            "verses": "1-6",
            "common": True
        }
    }

    def __init__(self):
        """
        Initializes the QuranValidator instance.

        The validator is stateless and uses class-level constants for all
        reference data. No configuration is required.

        Example:
            >>> validator = QuranValidator()
            >>> # Validator is ready to use immediately
        """
        # No initialization needed - all data is in class constants
        pass

    def validate_surah_number(self, surah_number: int) -> bool:
        """
        Validates whether a surah number is within the valid range.

        The Quran contains exactly 114 surahs, numbered 1 to 114.
        This method checks if the given number falls within this range.

        Args:
            surah_number: The surah number to validate (should be 1-114).

        Returns:
            bool: True if the surah number is valid (1-114), False otherwise.

        Example:
            >>> validator = QuranValidator()
            >>> validator.validate_surah_number(1)
            True
            >>> validator.validate_surah_number(114)
            True
            >>> validator.validate_surah_number(0)
            False
            >>> validator.validate_surah_number(115)
            False
        """
        return 1 <= surah_number <= 114

    def validate_verse_number(self, surah_number: int, verse_number: int) -> bool:
        """
        Validates whether a verse number is valid for a specific surah.

        Each surah has a different number of verses (ayat). This method
        verifies that the verse number exists within the specified surah.

        Args:
            surah_number: The surah number (1-114).
            verse_number: The verse (ayah) number to validate.

        Returns:
            bool: True if both surah and verse numbers are valid.

        Example:
            >>> validator = QuranValidator()
            >>> # Al-Fatiha has 7 verses
            >>> validator.validate_verse_number(1, 7)
            True
            >>> validator.validate_verse_number(1, 8)  # Invalid - only 7 verses
            False

            >>> # Al-Baqarah has 286 verses
            >>> validator.validate_verse_number(2, 255)  # Ayat al-Kursi
            True
            >>> validator.validate_verse_number(2, 300)  # Invalid
            False

        Note:
            Returns False if the surah number itself is invalid.
        """
        # First validate the surah number
        if not self.validate_surah_number(surah_number):
            return False

        # Get surah information
        surah_info = self.SURAH_INFO.get(surah_number)
        if not surah_info:
            return False

        # Validate verse number against surah's total verses
        return 1 <= verse_number <= surah_info['verses']

    def get_surah_info(self, surah_identifier: Any) -> Optional[Dict[str, Any]]:
        """
        Retrieves detailed information about a surah.

        This method accepts either a surah number or a Turkish surah name
        and returns a dictionary with the surah's details.

        Args:
            surah_identifier: Either:
                - int: Surah number (1-114)
                - str: Surah name in Turkish (e.g., "Fatiha", "Bakara")

        Returns:
            Optional[Dict[str, Any]]: Dictionary containing:
                - number (int): Surah number
                - name (str): Turkish surah name
                - verses (int): Total verse count
            Returns None if surah is not found.

        Example:
            >>> validator = QuranValidator()
            >>> # Lookup by number
            >>> info = validator.get_surah_info(36)
            >>> print(info)
            {'number': 36, 'name': 'Yasin', 'verses': 83}

            >>> # Lookup by Turkish name
            >>> info = validator.get_surah_info("Rahman")
            >>> print(info)
            {'number': 55, 'name': 'Rahman', 'verses': 78}

            >>> # Invalid lookup
            >>> info = validator.get_surah_info(999)
            >>> print(info)
            None
        """
        # Search by number if integer provided
        if isinstance(surah_identifier, int):
            if surah_identifier in self.SURAH_INFO:
                info = self.SURAH_INFO[surah_identifier]
                return {
                    'number': surah_identifier,
                    'name': info['name'],
                    'verses': info['verses']
                }

        # Search by name if string provided
        elif isinstance(surah_identifier, str):
            surah_name = surah_identifier.strip()
            # Case-insensitive comparison for flexibility
            for num, info in self.SURAH_INFO.items():
                if info['name'].lower() == surah_name.lower():
                    return {
                        'number': num,
                        'name': info['name'],
                        'verses': info['verses']
                    }

        return None

    def parse_surah_name(self, surah_name: str) -> Optional[int]:
        """
        Converts a Turkish surah name to its corresponding number.

        This method performs both exact and partial matching to find
        the surah number from a given name. Partial matching is useful
        when the AI returns abbreviated or slightly different names.

        Args:
            surah_name: The Turkish surah name to look up.

        Returns:
            Optional[int]: The surah number (1-114) if found, None otherwise.

        Example:
            >>> validator = QuranValidator()
            >>> # Exact match
            >>> validator.parse_surah_name("Fatiha")
            1
            >>> validator.parse_surah_name("Bakara")
            2

            >>> # Partial match
            >>> validator.parse_surah_name("İmran")  # Matches "Âl-i İmran"
            3

            >>> # Not found
            >>> validator.parse_surah_name("Unknown")
            None

        Matching Priority:
            1. Exact match (case-insensitive)
            2. Partial match (name contains search string)
        """
        if not surah_name:
            return None

        surah_name = surah_name.strip()

        # First pass: exact match (case-insensitive)
        for num, info in self.SURAH_INFO.items():
            if info['name'].lower() == surah_name.lower():
                return num

        # Second pass: partial match (substring search)
        for num, info in self.SURAH_INFO.items():
            if surah_name.lower() in info['name'].lower():
                return num

        return None

    def is_common_verse(self, surah_number: Optional[int], verse_number: Optional[Any]) -> bool:
        """
        Checks if a verse is commonly used in Islamic calligraphy.

        Common verses include Al-Fatiha, Ayat al-Kursi, and the final
        three surahs (Al-Ikhlas, Al-Falaq, An-Nas), which are frequently
        featured in Islamic art and calligraphy.

        Args:
            surah_number: The surah number to check.
            verse_number: The verse number (or None for entire surah).

        Returns:
            bool: True if the verse is commonly used in calligraphy.

        Example:
            >>> validator = QuranValidator()
            >>> # Ayat al-Kursi (2:255) is very common
            >>> validator.is_common_verse(2, 255)
            True

            >>> # Any verse from Al-Fatiha
            >>> validator.is_common_verse(1, 1)
            True

            >>> # Regular verse
            >>> validator.is_common_verse(3, 50)
            False
        """
        if not surah_number:
            return False

        # Check against known common verses
        for verse_info in self.COMMON_VERSES.values():
            if isinstance(verse_info, dict) and verse_info.get('surah') == surah_number:
                # Check for specific verse match
                if 'verse' in verse_info and verse_number == verse_info['verse']:
                    return True
                # Check if entire surah is marked as common
                if 'verses' in verse_info and verse_info.get('common'):
                    return True

        return False

    def get_verse_context(
        self,
        surah_number: Optional[int],
        verse_number: Optional[Any]
    ) -> Dict[str, Any]:
        """
        Provides contextual information about a verse reference.

        This method validates the verse reference and returns detailed
        contextual information including surah name, validation status,
        and any relevant notes about the verse's significance.

        Args:
            surah_number: The surah number to look up.
            verse_number: The verse number (can be None, int, or string).

        Returns:
            Dict[str, Any]: Context dictionary containing:
                - is_valid (bool): Whether the reference is valid
                - surah_name (str|None): Turkish name of the surah
                - surah_verses (int): Total verses in the surah
                - verse_valid (bool): Whether verse number is valid
                - is_common (bool): Whether verse is commonly used
                - notes (List[str]): Additional contextual notes

        Example:
            >>> validator = QuranValidator()
            >>> context = validator.get_verse_context(1, 1)
            >>> print(context['surah_name'])
            Fatiha
            >>> print(context['notes'])
            ['Surah Al-Fatiha is the main surah recited in prayers.']

            >>> context = validator.get_verse_context(112, 1)
            >>> print(context['notes'])
            ['Surah Al-Ikhlas is a short but important surah about Tawhid (oneness of God).']

        Note:
            The notes list may contain multiple pieces of contextual
            information about the verse's religious significance.
        """
        # Initialize context with default values
        context = {
            'is_valid': False,
            'surah_name': None,
            'is_common': False,
            'notes': []
        }

        # Return early if no surah number provided
        if not surah_number:
            return context

        # Get surah information
        surah_info = self.get_surah_info(surah_number)
        if surah_info:
            context['is_valid'] = True
            context['surah_name'] = surah_info['name']
            context['surah_verses'] = surah_info['verses']

        # Validate verse number if provided
        if verse_number:
            try:
                verse_num = int(verse_number)
                if self.validate_verse_number(surah_number, verse_num):
                    context['verse_valid'] = True
                    context['is_common'] = self.is_common_verse(surah_number, verse_num)
                else:
                    context['verse_valid'] = False
                    context['notes'].append(
                        f"Invalid verse number: Surah {surah_info['name']} has "
                        f"{surah_info['verses']} verses."
                    )
            except (ValueError, TypeError):
                # Handle non-numeric verse references (e.g., "1-7")
                context['notes'].append(f"Could not parse verse number: {verse_number}")

        # Add special notes for significant surahs
        if surah_number == 1:
            context['notes'].append("Surah Al-Fatiha is the main surah recited in prayers.")
        elif surah_number == 112:
            context['notes'].append("Surah Al-Ikhlas is a short but important surah about Tawhid (oneness of God).")
        elif surah_number in [113, 114]:
            context['notes'].append("Known as Al-Mu'awwidhatayn (The Protective Surahs).")

        return context

    def format_verse_reference(
        self,
        surah_number: Optional[int],
        verse_number: Optional[Any]
    ) -> str:
        """
        Formats a verse reference into a standardized string representation.

        This method creates a human-readable reference string combining
        the Turkish surah name with the numerical reference (surah:verse).

        Args:
            surah_number: The surah number (1-114).
            verse_number: The verse number (optional).

        Returns:
            str: Formatted reference string.
                 Examples: "Bakara 2:255", "Fatiha", "Unknown"

        Example:
            >>> validator = QuranValidator()
            >>> # Full reference with verse
            >>> validator.format_verse_reference(2, 255)
            'Bakara 2:255'

            >>> # Surah only
            >>> validator.format_verse_reference(36, None)
            'Yasin'

            >>> # Unknown surah
            >>> validator.format_verse_reference(None, None)
            'Unknown'

            >>> # Invalid surah number
            >>> validator.format_verse_reference(999, 1)
            'Surah 999'

        Format:
            - With verse: "{SurahName} {SurahNumber}:{VerseNumber}"
            - Without verse: "{SurahName}"
            - Unknown surah number: "Surah {number}"
            - No surah number: "Unknown"
        """
        # Handle missing surah number
        if not surah_number:
            return "Unknown"

        # Get surah information
        surah_info = self.get_surah_info(surah_number)
        if not surah_info:
            # Surah number provided but not found in database
            return f"Surah {surah_number}"

        surah_name = surah_info['name']

        # Return name only if no verse number
        if not verse_number:
            return surah_name

        # Return full reference with verse number
        return f"{surah_name} {surah_number}:{verse_number}"
