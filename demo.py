#!/usr/bin/env python3
"""
Arabic Calligraphy Extractor - Demo Script
Simple script for quick testing and demonstration.
"""

import sys
import os
from pathlib import Path

# Add module path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from claude_api_client import ClaudeAPIClient
from quran_validator import QuranValidator
from image_processor import ImageProcessor
from colorama import Fore, Style, init

init(autoreset=True)


def print_header():
    """Prints the demo header."""
    print(f"""
{Fore.CYAN}+==============================================================+
|                                                              |
|              DEMO - QUICK TEST                               |
|                                                              |
|        Arabic Calligraphy Extractor Test Mode                |
|                                                              |
+==============================================================+{Style.RESET_ALL}
""")


def test_quran_validator():
    """Tests the QuranValidator module."""
    print(f"\n{Fore.YELLOW}Quran Validator Test{Style.RESET_ALL}")
    print("=" * 60)

    validator = QuranValidator()

    # Test 1: Surah info
    print(f"\n1. Surah Info Test:")
    surah_info = validator.get_surah_info(1)
    print(f"   Surah 1: {surah_info['name']} - {surah_info['verses']} verses")

    surah_info = validator.get_surah_info(2)
    print(f"   Surah 2: {surah_info['name']} - {surah_info['verses']} verses")

    # Test 2: Surah name parse
    print(f"\n2. Surah Name Parse Test:")
    surah_num = validator.parse_surah_name("Fatiha")
    print(f"   'Fatiha' -> Surah {surah_num}")

    surah_num = validator.parse_surah_name("İhlas")
    print(f"   'Ihlas' -> Surah {surah_num}")

    # Test 3: Verse validation
    print(f"\n3. Verse Validation Test:")
    is_valid = validator.validate_verse_number(1, 7)
    print(f"   Fatiha 1:7 -> {Fore.GREEN}Valid{Style.RESET_ALL}" if is_valid else f"   Fatiha 1:7 -> {Fore.RED}Invalid{Style.RESET_ALL}")

    is_valid = validator.validate_verse_number(1, 10)
    print(f"   Fatiha 1:10 -> {Fore.GREEN}Valid{Style.RESET_ALL}" if is_valid else f"   Fatiha 1:10 -> {Fore.RED}Invalid{Style.RESET_ALL}")

    print(f"\n{Fore.GREEN}QuranValidator tests completed!{Style.RESET_ALL}")


def test_image_processor():
    """Tests the ImageProcessor module."""
    print(f"\n{Fore.YELLOW}Image Processor Test{Style.RESET_ALL}")
    print("=" * 60)

    processor = ImageProcessor()

    # Test 1: Supported formats
    print(f"\n1. Supported Formats:")
    for fmt in processor.supported_formats:
        print(f"   - {fmt}")

    # Test 2: Scan input folder
    print(f"\n2. Input Folder Scan:")
    input_dir = "data/input"
    if Path(input_dir).exists():
        images = processor.find_images(input_dir)
        if images:
            print(f"   {Fore.GREEN}{len(images)} images found{Style.RESET_ALL}")
            for img in images[:3]:  # Show first 3
                print(f"      - {Path(img).name}")
        else:
            print(f"   {Fore.YELLOW}No images found{Style.RESET_ALL}")
    else:
        print(f"   {Fore.RED}data/input folder does not exist{Style.RESET_ALL}")

    print(f"\n{Fore.GREEN}ImageProcessor tests completed!{Style.RESET_ALL}")


def test_api_connection():
    """Tests the API connection."""
    print(f"\n{Fore.YELLOW}API Connection Test{Style.RESET_ALL}")
    print("=" * 60)

    # .env check
    from dotenv import load_dotenv
    load_dotenv()

    api_key = os.getenv("ANTHROPIC_API_KEY")

    if not api_key:
        print(f"\n{Fore.RED}ANTHROPIC_API_KEY not found{Style.RESET_ALL}")
        print(f"\n{Fore.YELLOW}Please create a .env file:{Style.RESET_ALL}")
        print("   1. cp .env.example .env")
        print("   2. Edit .env file and add your API key")
        return

    print(f"\n{Fore.GREEN}API key found{Style.RESET_ALL}")
    print(f"   Key: {api_key[:10]}...{api_key[-4:]}")

    try:
        client = ClaudeAPIClient(model="claude-sonnet-4-20250514")
        print(f"\n{Fore.CYAN}Testing connection...{Style.RESET_ALL}")

        if client.test_connection():
            print(f"{Fore.GREEN}API connection successful!{Style.RESET_ALL}")
        else:
            print(f"{Fore.RED}API connection failed{Style.RESET_ALL}")
    except Exception as e:
        print(f"{Fore.RED}Error: {e}{Style.RESET_ALL}")


def main():
    """Main demo function."""
    print_header()

    print(f"""
{Fore.CYAN}This demo script tests the project's core modules.

Tests to run:
  1. QuranValidator - Quran surah and verse validation
  2. ImageProcessor - Image processing and metadata
  3. API Connection - Claude API connection
{Style.RESET_ALL}
""")

    input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")

    try:
        # Test 1: QuranValidator
        test_quran_validator()

        # Test 2: ImageProcessor
        test_image_processor()

        # Test 3: API Connection
        test_api_connection()

        print(f"""
{Fore.GREEN}{'='*60}
DEMO COMPLETED
{'='*60}{Style.RESET_ALL}

To run the full program:

  {Fore.CYAN}python src/main.py --input-dir data/input{Style.RESET_ALL}

or

  {Fore.CYAN}./run.sh{Style.RESET_ALL}

For detailed usage:

  {Fore.CYAN}python src/main.py --help{Style.RESET_ALL}
""")

    except KeyboardInterrupt:
        print(f"\n\n{Fore.YELLOW}Demo cancelled{Style.RESET_ALL}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Fore.RED}Error: {e}{Style.RESET_ALL}")
        sys.exit(1)


if __name__ == '__main__':
    main()
