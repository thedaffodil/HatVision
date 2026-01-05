"""
JSON Parser Module

This module provides robust JSON parsing utilities for extracting JSON
from AI model responses. It handles various edge cases including:
- Markdown code blocks (```json ... ```)
- Mixed text with embedded JSON
- Malformed JSON with common issues
- Multiple JSON objects in response
- Thinking tags from reasoning models (<think>...</think>)
- Unescaped newlines in strings
- Various encoding issues

Author: HatVision Project
Version: 2.0.0
"""

import re
import json
from typing import Dict, Any, Optional, Tuple


def clean_response_text(text: str) -> str:
    """
    Clean response text by removing common AI model artifacts.

    Args:
        text: Raw response text

    Returns:
        Cleaned text
    """
    if not text:
        return ""

    cleaned = text

    # Remove thinking tags (Qwen, DeepSeek, etc.)
    cleaned = re.sub(r'<think>[\s\S]*?</think>', '', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'<thinking>[\s\S]*?</thinking>', '', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'<thought>[\s\S]*?</thought>', '', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'<reasoning>[\s\S]*?</reasoning>', '', cleaned, flags=re.IGNORECASE)

    # Remove other common tags
    cleaned = re.sub(r'<output>|</output>', '', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'<response>|</response>', '', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'<answer>|</answer>', '', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'<result>|</result>', '', cleaned, flags=re.IGNORECASE)

    # Remove BOM and zero-width characters
    cleaned = cleaned.replace('\ufeff', '')
    cleaned = cleaned.replace('\u200b', '')
    cleaned = cleaned.replace('\u200c', '')
    cleaned = cleaned.replace('\u200d', '')
    cleaned = cleaned.replace('\u00a0', ' ')  # Non-breaking space to regular space

    return cleaned.strip()


def fix_json_string_escapes(json_text: str) -> str:
    """
    Fix common string escape issues in JSON.

    Args:
        json_text: JSON text with potential escape issues

    Returns:
        Fixed JSON text
    """
    if not json_text:
        return ""

    result = json_text

    # Fix unescaped newlines inside strings
    # This is tricky - we need to find strings and escape newlines inside them
    def escape_newlines_in_string(match):
        content = match.group(1)
        # Escape actual newlines (not \n sequences)
        content = content.replace('\n', '\\n')
        content = content.replace('\r', '\\r')
        content = content.replace('\t', '\\t')
        return f'"{content}"'

    # Try to fix strings with unescaped newlines
    # This pattern matches strings that might contain unescaped newlines
    try:
        # First, protect already escaped sequences
        result = result.replace('\\\\', '\x00DOUBLE_BACKSLASH\x00')
        result = result.replace('\\n', '\x00ESCAPED_N\x00')
        result = result.replace('\\r', '\x00ESCAPED_R\x00')
        result = result.replace('\\t', '\x00ESCAPED_T\x00')
        result = result.replace('\\"', '\x00ESCAPED_QUOTE\x00')

        # Now escape actual newlines
        result = result.replace('\n', '\\n')
        result = result.replace('\r', '\\r')
        result = result.replace('\t', '\\t')

        # Restore protected sequences
        result = result.replace('\x00DOUBLE_BACKSLASH\x00', '\\\\')
        result = result.replace('\x00ESCAPED_N\x00', '\\n')
        result = result.replace('\x00ESCAPED_R\x00', '\\r')
        result = result.replace('\x00ESCAPED_T\x00', '\\t')
        result = result.replace('\x00ESCAPED_QUOTE\x00', '\\"')
    except Exception:
        pass

    return result


def extract_json_from_response(response_text: str, verbose: bool = False) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """
    Extract and parse JSON from an AI model response.

    This function attempts multiple strategies to extract valid JSON:
    1. Direct JSON parsing
    2. Markdown code block extraction
    3. Brace-matching extraction
    4. Repair common JSON issues
    5. Manual field extraction

    Args:
        response_text: The raw response text from the AI model
        verbose: If True, print debug information

    Returns:
        Tuple of (parsed_json, error_message)
        - If successful: (dict, None)
        - If failed: (None, error_message)
    """
    if not response_text:
        return None, "Empty response"

    # Clean the response first
    original_text = response_text
    cleaned_text = clean_response_text(response_text)

    if verbose and cleaned_text != response_text.strip():
        print(f"  🧹 Cleaned response (removed {len(response_text) - len(cleaned_text)} chars)")

    # Strategy 1: Try direct JSON parsing first
    try:
        result = json.loads(cleaned_text)
        if isinstance(result, dict):
            if verbose:
                print(f"  ✓ Strategy 1: Direct JSON parse succeeded")
            return result, None
    except json.JSONDecodeError:
        pass

    # Strategy 2: Extract from markdown code blocks
    patterns = [
        r'```json\s*\n?([\s\S]*?)\n?\s*```',  # ```json with newlines
        r'```json([\s\S]*?)```',               # ```json without newlines
        r'```\s*\n?([\s\S]*?)\n?\s*```',       # ``` generic
    ]

    for i, pattern in enumerate(patterns):
        matches = re.findall(pattern, cleaned_text, re.MULTILINE)
        for match in matches:
            match_text = match.strip()
            # Try direct parse
            try:
                result = json.loads(match_text)
                if isinstance(result, dict):
                    if verbose:
                        print(f"  ✓ Strategy 2: Markdown block parse succeeded (pattern {i+1})")
                    return result, None
            except json.JSONDecodeError:
                pass

            # Try with escape fixes
            try:
                fixed = fix_json_string_escapes(match_text)
                result = json.loads(fixed)
                if isinstance(result, dict):
                    if verbose:
                        print(f"  ✓ Strategy 2: Markdown block parse succeeded after escape fix")
                    return result, None
            except json.JSONDecodeError:
                pass

    # Strategy 3: Find JSON object by brace matching
    json_text = extract_json_by_braces(cleaned_text)
    if json_text:
        # Try direct parse
        try:
            result = json.loads(json_text)
            if isinstance(result, dict):
                if verbose:
                    print(f"  ✓ Strategy 3: Brace matching parse succeeded")
                return result, None
        except json.JSONDecodeError:
            pass

        # Try with escape fixes
        try:
            fixed = fix_json_string_escapes(json_text)
            result = json.loads(fixed)
            if isinstance(result, dict):
                if verbose:
                    print(f"  ✓ Strategy 3: Brace matching parse succeeded after escape fix")
                return result, None
        except json.JSONDecodeError:
            pass

        # Try to repair and parse
        repaired = repair_json(json_text)
        if repaired:
            try:
                result = json.loads(repaired)
                if isinstance(result, dict):
                    if verbose:
                        print(f"  ✓ Strategy 3: Brace matching parse succeeded after repair")
                    return result, None
            except json.JSONDecodeError:
                pass

    # Strategy 4: Aggressive cleanup and try again
    temp_text = cleaned_text

    # Remove everything before first { and after last }
    first_brace = temp_text.find('{')
    last_brace = temp_text.rfind('}')

    if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
        json_candidate = temp_text[first_brace:last_brace + 1]

        # Apply multiple repair strategies
        repair_attempts = [
            json_candidate,
            fix_json_string_escapes(json_candidate),
            repair_json(json_candidate),
            repair_json(fix_json_string_escapes(json_candidate)),
            aggressive_json_repair(json_candidate),
        ]

        for attempt in repair_attempts:
            if attempt:
                try:
                    result = json.loads(attempt)
                    if isinstance(result, dict):
                        if verbose:
                            print(f"  ✓ Strategy 4: Aggressive cleanup succeeded")
                        return result, None
                except json.JSONDecodeError:
                    continue

    # Strategy 5: Try to extract key-value pairs manually
    extracted = extract_fields_manually(original_text)
    if extracted and len(extracted) >= 3:  # At least some fields found
        if verbose:
            print(f"  ✓ Strategy 5: Manual field extraction succeeded ({len(extracted)} fields)")
        return extracted, None

    # All strategies failed
    preview = original_text[:300] if len(original_text) > 300 else original_text
    return None, f"Could not parse JSON from response: {preview}"


def extract_json_by_braces(text: str) -> Optional[str]:
    """
    Extract JSON by matching braces.

    Args:
        text: Input text potentially containing JSON

    Returns:
        Extracted JSON string or None
    """
    # Find the first {
    start = text.find('{')
    if start == -1:
        return None

    # Count braces to find matching }
    brace_count = 0
    in_string = False
    escape_next = False

    for i, char in enumerate(text[start:], start):
        if escape_next:
            escape_next = False
            continue

        if char == '\\':
            escape_next = True
            continue

        if char == '"' and not escape_next:
            in_string = not in_string
            continue

        if not in_string:
            if char == '{':
                brace_count += 1
            elif char == '}':
                brace_count -= 1
                if brace_count == 0:
                    return text[start:i + 1]

    # No matching brace found, return from first { to last }
    last_brace = text.rfind('}')
    if last_brace > start:
        return text[start:last_brace + 1]

    return None


def repair_json(json_text: str) -> Optional[str]:
    """
    Attempt to repair common JSON issues.

    Args:
        json_text: Potentially malformed JSON string

    Returns:
        Repaired JSON string or None
    """
    if not json_text:
        return None

    repaired = json_text

    # Fix common issues
    repairs = [
        # Fix unquoted keys (simple cases)
        (r'(\{|,)\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*:', r'\1"\2":'),

        # Fix single quotes to double quotes
        (r"'([^']*)'(\s*[,}\]])", r'"\1"\2'),
        (r":\s*'([^']*)'", r': "\1"'),

        # Fix trailing commas
        (r',(\s*[}\]])', r'\1'),

        # Fix missing commas between key-value pairs
        (r'"\s*\n\s*"', '",\n"'),
        (r'}\s*\n\s*"', '},\n"'),
        (r']\s*\n\s*"', '],\n"'),

        # Fix True/False/None to true/false/null
        (r':\s*True\b', ': true'),
        (r':\s*False\b', ': false'),
        (r':\s*None\b', ': null'),
        (r'\bTrue\b', 'true'),
        (r'\bFalse\b', 'false'),
        (r'\bNone\b', 'null'),

        # Remove comments
        (r'//[^\n]*\n', '\n'),
        (r'/\*[\s\S]*?\*/', ''),

        # Fix double commas
        (r',\s*,', ','),

        # Fix missing quotes around string values (simple cases)
        (r':\s*([a-zA-Z][a-zA-Z0-9_]*)\s*([,}])', r': "\1"\2'),
    ]

    for pattern, replacement in repairs:
        try:
            repaired = re.sub(pattern, replacement, repaired)
        except re.error:
            continue

    return repaired


def aggressive_json_repair(json_text: str) -> Optional[str]:
    """
    Aggressively attempt to repair severely malformed JSON.

    Args:
        json_text: Severely malformed JSON string

    Returns:
        Repaired JSON string or None
    """
    if not json_text:
        return None

    repaired = json_text

    # Remove all control characters except newline and tab
    repaired = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', repaired)

    # Fix unescaped quotes inside strings (very aggressive)
    # Look for patterns like "text "quoted" more text"
    # This is risky but sometimes necessary

    # Replace smart quotes with regular quotes
    repaired = repaired.replace('"', '"')
    repaired = repaired.replace('"', '"')
    repaired = repaired.replace(''', "'")
    repaired = repaired.replace(''', "'")

    # Fix escaped forward slashes (not necessary in JSON but some models do it)
    repaired = repaired.replace('\\/', '/')

    # Try to fix broken unicode escapes
    repaired = re.sub(r'\\u([^0-9a-fA-F])', r'u\1', repaired)

    # Apply standard repairs
    repaired = repair_json(repaired)

    # Fix string escapes
    repaired = fix_json_string_escapes(repaired)

    return repaired


def extract_fields_manually(text: str) -> Optional[Dict[str, Any]]:
    """
    Manually extract key-value pairs when JSON parsing fails completely.

    This is a last-resort extraction that looks for known field patterns.

    Args:
        text: Response text

    Returns:
        Dictionary with extracted fields or None
    """
    result = {}

    # Known fields and their patterns (more robust patterns)
    field_patterns = [
        # Arabic text - handle multiline and special characters
        ('arabic_text', [
            r'"arabic_text"\s*:\s*"((?:[^"\\]|\\.)*)"\s*[,}]',
            r'"arabic_text"\s*:\s*"([^"]*)"',
            r'arabic_text["\s:]+([^\n"]+)',
        ]),
        ('latinized_transcription', [
            r'"latinized_transcription"\s*:\s*"((?:[^"\\]|\\.)*)"\s*[,}]',
            r'"latinized_transcription"\s*:\s*"([^"]*)"',
        ]),
        ('turkish_translation', [
            r'"turkish_translation"\s*:\s*"((?:[^"\\]|\\.)*)"\s*[,}]',
            r'"turkish_translation"\s*:\s*"([^"]*)"',
        ]),
        ('english_translation', [
            r'"english_translation"\s*:\s*"((?:[^"\\]|\\.)*)"\s*[,}]',
            r'"english_translation"\s*:\s*"([^"]*)"',
        ]),
        ('is_quran_verse', [
            r'"is_quran_verse"\s*:\s*(true|false)',
            r'is_quran_verse["\s:]+\s*(true|false)',
        ]),
        ('surah_name_turkish', [
            r'"surah_name_turkish"\s*:\s*"([^"]*)"',
            r'"surah_name_turkish"\s*:\s*null',
        ]),
        ('surah_name_english', [
            r'"surah_name_english"\s*:\s*"([^"]*)"',
            r'"surah_name_english"\s*:\s*null',
        ]),
        ('verse_number', [
            r'"verse_number"\s*:\s*"([^"]*)"',
            r'"verse_number"\s*:\s*(\d+)',
            r'"verse_number"\s*:\s*null',
        ]),
        ('reasoning_turkish', [
            r'"reasoning_turkish"\s*:\s*"((?:[^"\\]|\\.)*)"\s*[,}]',
            r'"reasoning_turkish"\s*:\s*"([^"]*)"',
        ]),
        ('reasoning_english', [
            r'"reasoning_english"\s*:\s*"((?:[^"\\]|\\.)*)"\s*[,}]',
            r'"reasoning_english"\s*:\s*"([^"]*)"',
        ]),
        ('confidence', [
            r'"confidence"\s*:\s*([0-9.]+)',
        ]),
        ('calligraphy_complexity', [
            r'"calligraphy_complexity"\s*:\s*(\d+)',
        ]),
        ('complexity_reasoning', [
            r'"complexity_reasoning"\s*:\s*"((?:[^"\\]|\\.)*)"\s*[,}]',
            r'"complexity_reasoning"\s*:\s*"([^"]*)"',
        ]),
        ('technical_notes_turkish', [
            r'"technical_notes_turkish"\s*:\s*"((?:[^"\\]|\\.)*)"\s*[,}]',
            r'"technical_notes_turkish"\s*:\s*"([^"]*)"',
        ]),
        ('technical_notes_english', [
            r'"technical_notes_english"\s*:\s*"((?:[^"\\]|\\.)*)"\s*[,}]',
            r'"technical_notes_english"\s*:\s*"([^"]*)"',
        ]),
    ]

    for field_name, patterns in field_patterns:
        for pattern in patterns:
            try:
                match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
                if match:
                    value = match.group(1) if match.lastindex else None

                    # Convert types
                    if field_name == 'is_quran_verse':
                        result[field_name] = value.lower() == 'true' if value else False
                    elif field_name == 'confidence':
                        try:
                            result[field_name] = float(value) if value else 0.0
                        except (ValueError, TypeError):
                            result[field_name] = 0.0
                    elif field_name == 'calligraphy_complexity':
                        try:
                            result[field_name] = int(value) if value else 3
                        except (ValueError, TypeError):
                            result[field_name] = 3
                    elif field_name in ['surah_name_turkish', 'surah_name_english', 'verse_number']:
                        result[field_name] = value if value and value != 'null' else None
                    else:
                        # Unescape JSON string escapes
                        if value:
                            value = value.replace('\\n', '\n')
                            value = value.replace('\\r', '\r')
                            value = value.replace('\\t', '\t')
                            value = value.replace('\\"', '"')
                            value = value.replace('\\\\', '\\')
                        result[field_name] = value or ""
                    break  # Found a match, move to next field
            except Exception:
                continue

    return result if result else None


def get_default_result() -> Dict[str, Any]:
    """
    Return a dictionary with default values for all expected fields.

    Returns:
        Dictionary with default values
    """
    return {
        "arabic_text": "",
        "latinized_transcription": "",
        "turkish_translation": "",
        "english_translation": "",
        "is_quran_verse": False,
        "surah_name_turkish": None,
        "surah_name_english": None,
        "verse_number": None,
        "reasoning_turkish": "",
        "reasoning_english": "",
        "confidence": 0.0,
        "calligraphy_complexity": 3,
        "complexity_reasoning": "",
        "technical_notes_turkish": "",
        "technical_notes_english": ""
    }


def parse_ai_response(response_text: str, verbose: bool = False) -> Dict[str, Any]:
    """
    Parse an AI response and return a result dictionary.

    This is the main entry point for parsing AI responses.
    Always returns a valid dictionary with all expected fields.

    Args:
        response_text: The raw response text from the AI model
        verbose: If True, print debug information

    Returns:
        Dictionary with parsed results or defaults with error info
    """
    default_result = get_default_result()

    try:
        parsed, error = extract_json_from_response(response_text, verbose)

        if parsed:
            # Merge parsed result with defaults (defaults first, then parsed overwrites)
            default_result.update(parsed)
            return default_result
        else:
            # Return error result
            if verbose:
                print(f"  ⚠️ JSON parse error: {error}")

            error_preview = response_text[:200] if response_text else 'empty'
            default_result["reasoning_turkish"] = f"API yanıtı JSON formatında değil: {error_preview}"
            default_result["reasoning_english"] = f"API response is not in JSON format: {error_preview}"
            default_result["complexity_reasoning"] = "JSON parse error"
            default_result["technical_notes_turkish"] = "JSON parse hatası"
            default_result["technical_notes_english"] = "JSON parse error"

            return default_result

    except Exception as e:
        # Catch any unexpected errors to prevent crashes
        if verbose:
            print(f"  ❌ Unexpected error in JSON parsing: {e}")

        default_result["reasoning_turkish"] = f"JSON parsing hatası: {str(e)}"
        default_result["reasoning_english"] = f"JSON parsing error: {str(e)}"
        default_result["complexity_reasoning"] = "Critical parse error"
        default_result["technical_notes_turkish"] = "Kritik hata"
        default_result["technical_notes_english"] = "Critical error"

        return default_result
