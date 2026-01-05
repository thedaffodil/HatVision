"""
Utility Functions Module for Arabic Calligraphy Extractor
=========================================================

This module provides a collection of utility functions and helper classes
used throughout the Arabic Calligraphy Extractor application. It includes:

- Configuration file loading (YAML format)
- Logging setup with colored console output
- Progress tracking and display utilities
- File size formatting and path utilities
- Model validation for AI providers
- Text manipulation helpers

The utilities are designed to be reusable across different parts of the
application and provide consistent formatting and error handling.

Dependencies:
    - os: Operating system interface for environment variables
    - sys: System-specific parameters (stdout for logging)
    - yaml: YAML configuration file parsing
    - logging: Python's built-in logging framework
    - pathlib: Object-oriented filesystem paths
    - datetime: Date and time operations
    - typing: Type hints for better code documentation
    - colorama: Cross-platform colored terminal text

Author: HatVision Project
Version: 1.0.0
"""

import os
import sys
import yaml
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
from colorama import Fore, Style, init

# =============================================================================
# COLORAMA INITIALIZATION
# =============================================================================
# Initialize colorama for cross-platform colored terminal output.
# autoreset=True automatically resets colors after each print statement,
# preventing color bleeding into subsequent output.
init(autoreset=True)


# =============================================================================
# CONFIGURATION MANAGEMENT
# =============================================================================

def load_config(config_path: str = "config.yaml") -> Dict[str, Any]:
    """
    Loads and parses a YAML configuration file.

    This function reads the application configuration from a YAML file,
    which contains settings for API providers, processing options,
    output formatting, and logging preferences.

    The function handles missing files and parsing errors gracefully,
    returning an empty dictionary when the configuration cannot be loaded.
    This allows the application to continue with default settings.

    Args:
        config_path: Path to the YAML configuration file.
                    Defaults to "config.yaml" in the current directory.

    Returns:
        Dict[str, Any]: A dictionary containing the parsed configuration.
                       Returns an empty dict if the file is missing or invalid.

    Example:
        >>> config = load_config("config.yaml")
        >>> api_provider = config.get('api', {}).get('default_provider', 'anthropic')
        >>> print(f"Using provider: {api_provider}")

    Configuration Structure:
        - api: API provider settings (model names, tokens, timeouts)
        - processing: Image processing settings (batch size, formats)
        - output: Excel output settings (filename, formatting)
        - prompts: System prompts for AI analysis
        - logging: Logging configuration (level, file, format)
    """
    try:
        # Open file with UTF-8 encoding to support special characters
        # in configuration values (e.g., Turkish characters in prompts)
        with open(config_path, 'r', encoding='utf-8') as f:
            # safe_load prevents arbitrary Python object execution
            # that could be embedded in malicious YAML files
            config = yaml.safe_load(f)
            # Return empty dict if file is empty (yaml returns None)
            return config or {}
    except FileNotFoundError:
        # Configuration file is optional - warn user but don't fail
        print(f"{Fore.YELLOW}Configuration file not found: {config_path}")
        print(f"{Fore.YELLOW}Default settings will be used.")
        return {}
    except Exception as e:
        # Catch YAML parsing errors and other unexpected issues
        print(f"{Fore.RED}Error loading configuration file: {e}")
        return {}


# =============================================================================
# LOGGING SETUP
# =============================================================================

def setup_logging(
    level: str = "INFO",
    log_file: Optional[str] = None,
    colored: bool = True
) -> logging.Logger:
    """
    Configures and returns a logger instance for the application.

    This function sets up a logging configuration that supports both
    console output (with optional colors) and file output. The logger
    is configured with the name 'CalligraphyExtractor' for consistent
    identification across the application.

    The function creates necessary directories for log files and
    configures appropriate formatters for each output handler.

    Args:
        level: Logging level as a string. Valid values are:
              - "DEBUG": Detailed diagnostic information
              - "INFO": Confirmation of expected behavior
              - "WARNING": Indication of potential problems
              - "ERROR": Serious issues preventing function execution
              - "CRITICAL": Severe errors causing program termination
        log_file: Path to the log file. If None, logging is console-only.
                 Parent directories are created automatically if needed.
        colored: If True, console output uses simplified colored format.
                If False, console uses the same format as file output.

    Returns:
        logging.Logger: Configured logger instance ready for use.

    Example:
        >>> logger = setup_logging(level="DEBUG", log_file="logs/app.log")
        >>> logger.info("Application started")
        >>> logger.error("An error occurred")

    Log Format:
        - Console (colored): "LEVEL - message"
        - Console/File (standard): "timestamp - name - LEVEL - message"
    """
    # Create a named logger for the application
    # Using a specific name allows filtering and identification
    logger = logging.getLogger('CalligraphyExtractor')

    # Set the minimum logging level
    # getattr safely handles invalid level strings by defaulting to INFO
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    # Define log message formats
    # Colored console format is simplified for readability
    if colored:
        console_format = '%(levelname)s - %(message)s'
    else:
        console_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

    # File format includes timestamp for historical reference
    file_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

    # Configure console handler for stdout
    # StreamHandler(sys.stdout) ensures output goes to stdout, not stderr
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)  # Allow all messages through
    console_handler.setFormatter(logging.Formatter(console_format))
    logger.addHandler(console_handler)

    # Configure file handler if a log file path is specified
    if log_file:
        # Create parent directories if they don't exist
        # This prevents FileNotFoundError when creating the log file
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        # FileHandler with UTF-8 encoding for proper Turkish character support
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(logging.Formatter(file_format))
        logger.addHandler(file_handler)

    return logger


# =============================================================================
# USER INTERFACE UTILITIES
# =============================================================================

def print_banner():
    """
    Displays the application startup banner in the console.

    This function prints a decorative ASCII art banner that identifies
    the application and its purpose. The banner is displayed in cyan
    color for visual distinction.

    The banner includes:
    - Application name: "ARABIC CALLIGRAPHY TEXT EXTRACTOR"
    - Subtitle describing the functionality

    This function is typically called once at application startup
    to provide a clear visual indicator that the program has begun.

    Returns:
        None: Output is printed directly to the console.
    """
    banner = f"""
{Fore.CYAN}+==============================================================+
|                                                              |
|        ARABIC CALLIGRAPHY TEXT EXTRACTOR                     |
|                                                              |
|        AI-Powered Visual Analysis and Quran Detection        |
|                                                              |
+==============================================================+{Style.RESET_ALL}
"""
    print(banner)


def print_progress_bar(
    iteration: int,
    total: int,
    prefix: str = '',
    suffix: str = '',
    length: int = 50,
    fill: str = '█'
):
    """
    Prints a text-based progress bar to the console.

    This function creates a visual progress indicator that updates
    in-place on the same line. It's useful for showing the progress
    of long-running operations like batch image processing.

    The progress bar uses carriage return (\\r) to overwrite the
    previous output, creating an animated effect.

    Args:
        iteration: Current progress count (0 to total).
        total: Total number of items to process.
        prefix: Text displayed before the progress bar.
        suffix: Text displayed after the progress bar.
        length: Character length of the progress bar (default: 50).
        fill: Character used to fill the completed portion (default: █).

    Returns:
        None: Output is printed directly to the console.

    Example:
        >>> for i in range(101):
        ...     print_progress_bar(i, 100, prefix='Progress:', suffix='Complete')
        ...     time.sleep(0.1)
        Progress: |██████████████████████████████████████████████████| 100.0% Complete

    Note:
        When iteration equals total, a newline is printed to move
        the cursor to the next line after completion.
    """
    # Calculate percentage completion
    percent = f"{100 * (iteration / float(total)):.1f}"

    # Calculate how many fill characters to display
    filled_length = int(length * iteration // total)

    # Create the bar string: filled portion + unfilled portion
    bar = fill * filled_length + '-' * (length - filled_length)

    # Print the progress bar with carriage return for in-place update
    # end='\r' prevents newline, allowing the next update to overwrite
    print(f'\r{prefix} |{bar}| {percent}% {suffix}', end='\r')

    # Print newline when complete to move cursor to next line
    if iteration == total:
        print()


# =============================================================================
# FILE AND PATH UTILITIES
# =============================================================================

def format_file_size(size_bytes: int) -> str:
    """
    Converts a file size in bytes to a human-readable string.

    This function iteratively divides the byte count by 1024 to find
    the appropriate unit (B, KB, MB, GB, TB, PB), providing a readable
    representation of file sizes.

    Args:
        size_bytes: File size in bytes (integer).

    Returns:
        str: Formatted size string with unit (e.g., "1.50 MB", "256.00 KB").

    Example:
        >>> format_file_size(1536)
        '1.50 KB'
        >>> format_file_size(1048576)
        '1.00 MB'
        >>> format_file_size(1073741824)
        '1.00 GB'

    Supported Units:
        - B (Bytes): 0-1023 bytes
        - KB (Kilobytes): 1024 bytes
        - MB (Megabytes): 1024² bytes
        - GB (Gigabytes): 1024³ bytes
        - TB (Terabytes): 1024⁴ bytes
        - PB (Petabytes): 1024⁵ bytes
    """
    # Iterate through units, dividing by 1024 each time
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    # If we exceed TB, return in PB (petabytes)
    return f"{size_bytes:.2f} PB"


def get_timestamp(format_str: str = "%Y%m%d_%H%M%S") -> str:
    """
    Returns the current date/time as a formatted string.

    This function generates timestamps for use in filenames, log entries,
    and other time-sensitive operations. The default format produces
    a filename-safe string without special characters.

    Args:
        format_str: strftime format string for the output.
                   Default: "%Y%m%d_%H%M%S" produces "20241225_143052"

    Returns:
        str: Formatted timestamp string.

    Example:
        >>> get_timestamp()  # Default format
        '20241225_143052'
        >>> get_timestamp("%Y-%m-%d %H:%M:%S")  # ISO-like format
        '2024-12-25 14:30:52'
        >>> get_timestamp("%B %d, %Y")  # Human-readable
        'December 25, 2024'

    Common Format Codes:
        %Y: 4-digit year (2024)
        %m: 2-digit month (01-12)
        %d: 2-digit day (01-31)
        %H: 24-hour (00-23)
        %M: Minute (00-59)
        %S: Second (00-59)
    """
    return datetime.now().strftime(format_str)


def ensure_dir(directory: str) -> Path:
    """
    Ensures that a directory exists, creating it if necessary.

    This function creates the specified directory and all parent
    directories if they don't exist. It's safe to call even if
    the directory already exists.

    Args:
        directory: Path to the directory to ensure exists.

    Returns:
        Path: A Path object representing the directory.

    Example:
        >>> output_dir = ensure_dir("output/reports/2024")
        >>> print(output_dir.exists())
        True

    Note:
        Uses mkdir(parents=True, exist_ok=True) which:
        - parents=True: Creates parent directories as needed
        - exist_ok=True: Doesn't raise an error if dir exists
    """
    dir_path = Path(directory)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path


def safe_filename(filename: str) -> str:
    """
    Sanitizes a filename by removing or replacing invalid characters.

    This function ensures a filename is safe for use on most filesystems
    by replacing characters that are prohibited in Windows, macOS, or
    Linux filenames with underscores.

    Args:
        filename: Original filename that may contain invalid characters.

    Returns:
        str: Sanitized filename safe for filesystem use.

    Example:
        >>> safe_filename("my:file<name>.txt")
        'my_file_name_.txt'
        >>> safe_filename("report|2024?.xlsx")
        'report_2024_.xlsx'

    Invalid Characters Replaced:
        < > : " / \\ | ? *

    Note:
        This function does not handle reserved Windows filenames
        (CON, PRN, AUX, NUL, COM1-9, LPT1-9) or length restrictions.
    """
    # Characters that are invalid in Windows filenames
    # These are also problematic on other systems
    invalid_chars = '<>:"/\\|?*'

    # Replace each invalid character with underscore
    for char in invalid_chars:
        filename = filename.replace(char, '_')

    return filename


# =============================================================================
# API AND MODEL UTILITIES
# =============================================================================

def validate_api_key(api_key: Optional[str]) -> bool:
    """
    Performs basic validation on an Anthropic API key format.

    This function checks if an API key follows the expected format
    for Anthropic API keys (starting with 'sk-' and minimum length).
    Note that this only validates the format, not whether the key
    is actually valid for authentication.

    Args:
        api_key: The API key string to validate.

    Returns:
        bool: True if the key appears to be valid format, False otherwise.

    Example:
        >>> validate_api_key("sk-ant-api03-xxxxxxxxxxxx")
        True
        >>> validate_api_key("invalid-key")
        False
        >>> validate_api_key(None)
        False

    Validation Rules:
        - Must not be None or empty
        - Must start with 'sk-'
        - Must be at least 20 characters long

    Note:
        This is a format check only. The key may still be invalid,
        expired, or lack necessary permissions.
    """
    # Check for None or empty string
    if not api_key:
        return False

    # Anthropic API keys start with 'sk-' prefix
    if not api_key.startswith('sk-'):
        return False

    # Minimum length check (actual keys are much longer)
    if len(api_key) < 20:
        return False

    return True


def validate_model_name(model: str) -> bool:
    """
    Checks if a model name is in the list of supported AI models.

    This function validates model names against known Claude (Anthropic)
    and Gemini (Google) models that are supported by this application.

    Args:
        model: The model name to validate.

    Returns:
        bool: True if the model is supported, False otherwise.

    Example:
        >>> validate_model_name("claude-sonnet-4-20250514")
        True
        >>> validate_model_name("gemini-1.5-pro")
        True
        >>> validate_model_name("gpt-4")
        False

    Supported Models:
        Claude (Anthropic):
            - claude-opus-4-20250514
            - claude-sonnet-4-20250514
            - claude-sonnet-4-5-20250929
            - claude-haiku-4-5-20251001

        Gemini (Google):
            - gemini-3-pro-preview
            - gemini-2.5-pro
            - gemini-2.0-flash-exp
            - gemini-1.5-pro
            - gemini-1.5-flash
            - gemini-1.0-pro-vision
    """
    # List of supported Claude models from Anthropic
    claude_models = [
        "claude-opus-4-20250514",
        "claude-sonnet-4-20250514",
        "claude-sonnet-4-5-20250929",
        "claude-haiku-4-5-20251001",
    ]

    # List of supported Gemini models from Google
    gemini_models = [
        "gemini-3-pro-preview",
        "gemini-2.5-pro",
        "gemini-2.0-flash-exp",
        "gemini-1.5-pro",
        "gemini-1.5-flash",
        "gemini-1.0-pro-vision"
    ]

    return model in claude_models or model in gemini_models


def get_provider_from_model(model: str) -> str:
    """
    Determines the API provider based on the model name.

    This function examines the model name prefix to identify which
    AI provider (Anthropic or Google) should be used for API calls.

    Args:
        model: The model name to analyze.

    Returns:
        str: The provider identifier:
            - "anthropic" for Claude models
            - "google" for Gemini models
            - "unknown" for unrecognized models

    Example:
        >>> get_provider_from_model("claude-sonnet-4-20250514")
        'anthropic'
        >>> get_provider_from_model("gemini-1.5-pro")
        'google'
        >>> get_provider_from_model("gpt-4")
        'unknown'

    Note:
        This function uses simple prefix matching, assuming all Claude
        models start with "claude" and Gemini models with "gemini".
    """
    if model.startswith("claude"):
        return "anthropic"
    elif model.startswith("gemini"):
        return "google"
    else:
        return "unknown"


# =============================================================================
# TEXT MANIPULATION UTILITIES
# =============================================================================

def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncates text to a specified maximum length with a suffix.

    This function is useful for displaying previews of long text
    in logs, summaries, or user interfaces where space is limited.

    Args:
        text: The text to potentially truncate.
        max_length: Maximum allowed length including suffix (default: 100).
        suffix: String to append if truncation occurs (default: "...").

    Returns:
        str: Original text if within limit, or truncated with suffix.

    Example:
        >>> truncate_text("This is a very long text", max_length=15)
        'This is a ve...'
        >>> truncate_text("Short", max_length=100)
        'Short'
        >>> truncate_text("Hello World", max_length=8, suffix="~")
        'Hello W~'

    Note:
        The returned string length will be at most max_length,
        including the suffix when truncation occurs.
    """
    # Return original if within limit
    if len(text) <= max_length:
        return text

    # Calculate truncation point to leave room for suffix
    return text[:max_length - len(suffix)] + suffix


# =============================================================================
# DICTIONARY UTILITIES
# =============================================================================

def merge_dicts(dict1: Dict, dict2: Dict) -> Dict:
    """
    Merges two dictionaries with the second taking priority.

    This function creates a shallow copy of the first dictionary
    and updates it with values from the second. Keys present in
    both dictionaries will have values from dict2.

    Args:
        dict1: Base dictionary (lower priority).
        dict2: Override dictionary (higher priority).

    Returns:
        Dict: New dictionary containing merged key-value pairs.

    Example:
        >>> default_config = {'timeout': 30, 'retries': 3}
        >>> user_config = {'timeout': 60}
        >>> merged = merge_dicts(default_config, user_config)
        >>> print(merged)
        {'timeout': 60, 'retries': 3}

    Note:
        This is a shallow merge. Nested dictionaries are not
        recursively merged - they are replaced entirely.
    """
    # Create a copy to avoid modifying the original
    result = dict1.copy()
    # Update with dict2 values (overwrites on conflict)
    result.update(dict2)
    return result


# =============================================================================
# OUTPUT SUMMARY UTILITIES
# =============================================================================

def print_summary(
    total_images: int,
    successful: int,
    failed: int,
    duration_seconds: float,
    output_file: str
):
    """
    Prints a formatted summary of the processing results.

    This function displays a comprehensive summary after batch
    processing is complete, including statistics on success/failure
    rates, timing information, and the output file location.

    Args:
        total_images: Total number of images that were processed.
        successful: Number of images successfully analyzed.
        failed: Number of images that failed analysis.
        duration_seconds: Total processing time in seconds.
        output_file: Path to the generated Excel output file.

    Returns:
        None: Output is printed directly to the console.

    Example Output:
        ============================================================
        PROCESSING COMPLETED
        ============================================================

        Statistics:
           - Total Images      : 50
           - Successful        : 48
           - Failed            : 2
           - Success Rate      : 96.0%

        Duration              : 125.50 seconds
        Average Time          : 2.51 seconds/image

        Output File           : output/analysis_20241225.xlsx

        Excel report generated successfully!

    Color Coding:
        - Successful count: Green
        - Failed count: Red
        - Success rate: Cyan
        - Output file: Yellow
        - Completion message: Green
    """
    # Calculate success rate, handling division by zero
    success_rate = (successful / total_images * 100) if total_images > 0 else 0

    # Calculate average processing time per image
    avg_time = duration_seconds / total_images if total_images > 0 else 0

    # Format and print the summary with color coding
    summary = f"""
{Fore.GREEN}{'='*60}
PROCESSING COMPLETED
{'='*60}{Style.RESET_ALL}

Statistics:
   - Total Images      : {total_images}
   - Successful        : {Fore.GREEN}{successful}{Style.RESET_ALL}
   - Failed            : {Fore.RED}{failed}{Style.RESET_ALL}
   - Success Rate      : {Fore.CYAN}{success_rate:.1f}%{Style.RESET_ALL}

Duration              : {duration_seconds:.2f} seconds
Average Time          : {avg_time:.2f} seconds/image

Output File           : {Fore.YELLOW}{output_file}{Style.RESET_ALL}

{Fore.GREEN}Excel report generated successfully!{Style.RESET_ALL}
"""
    print(summary)


# =============================================================================
# PROGRESS TRACKER CLASS
# =============================================================================

class ProgressTracker:
    """
    A class for tracking and displaying progress of long-running operations.

    This class provides an object-oriented approach to progress tracking,
    maintaining state across multiple update calls. It displays a visual
    progress bar with percentage, count, and estimated time remaining (ETA).

    The tracker calculates ETA based on the elapsed time and current
    progress rate, providing useful feedback for batch operations.

    Attributes:
        total (int): Total number of items to process.
        current (int): Number of items processed so far.
        description (str): Text description shown before the progress bar.
        start_time (datetime): When tracking began (for ETA calculation).

    Example:
        >>> tracker = ProgressTracker(total=100, description="Processing images")
        >>> for image in images:
        ...     process_image(image)
        ...     tracker.update()
        Processing images: [████████████████████░░░░░░░░░░░░░░░░░░░░] 50.0% (50/100) ETA: 30s
        >>> tracker.finish()
        Completed!

    Progress Bar Format:
        {description}: [{filled}{unfilled}] {percent}% ({current}/{total}) ETA: {seconds}s

    Visual Elements:
        - █ (filled block): Represents completed portion
        - ░ (empty block): Represents remaining portion
    """

    def __init__(self, total: int, description: str = "Processing"):
        """
        Initializes the progress tracker.

        Args:
            total: Total number of items to be processed.
                  Must be greater than 0 for meaningful progress display.
            description: Text label to display before the progress bar.
                        Describes the operation being tracked.

        Example:
            >>> tracker = ProgressTracker(total=50, description="Analyzing calligraphy")
        """
        self.total = total
        self.current = 0
        self.description = description
        # Record start time for ETA calculation
        self.start_time = datetime.now()

    def update(self, increment: int = 1):
        """
        Updates the progress counter and refreshes the display.

        This method should be called after each item is processed.
        It increments the current count and updates the progress bar.

        Args:
            increment: Number to add to current progress (default: 1).
                      Use values > 1 for batch updates.

        Example:
            >>> tracker.update()      # Increment by 1
            >>> tracker.update(5)     # Increment by 5 (batch update)
        """
        self.current += increment
        self._print_progress()

    def _print_progress(self):
        """
        Internal method to render and display the progress bar.

        This method calculates the visual representation of progress,
        including percentage, filled/unfilled bar sections, and
        estimated time remaining based on current processing rate.

        The method uses carriage return (\\r) to update in-place,
        creating an animated progress effect in the terminal.

        Note:
            This is a private method (prefixed with _) and should
            not be called directly from outside the class.
        """
        # Guard against division by zero
        if self.total == 0:
            return

        # Calculate percentage completion
        percent = (self.current / self.total) * 100

        # Calculate elapsed time for ETA
        elapsed = (datetime.now() - self.start_time).total_seconds()

        # Calculate ETA based on current rate
        if self.current > 0:
            # Rate = items per second, then calculate remaining time
            eta = (elapsed / self.current) * (self.total - self.current)
            eta_str = f"ETA: {eta:.0f}s"
        else:
            # Can't calculate ETA with no progress yet
            eta_str = "ETA: --"

        # Build the visual progress bar
        bar_length = 40  # Total character width of the bar
        filled = int(bar_length * self.current / self.total)
        bar = '█' * filled + '░' * (bar_length - filled)

        # Print with carriage return for in-place update
        print(
            f'\r{self.description}: [{bar}] {percent:.1f}% ({self.current}/{self.total}) {eta_str}',
            end=''
        )

        # Print newline when complete
        if self.current >= self.total:
            print()  # Move to new line

    def finish(self):
        """
        Marks the progress as complete and displays a completion message.

        This method ensures the progress bar shows 100% completion
        and prints a colored "Completed!" message. It should be called
        when all processing is done, even if update() was already
        called for the final item.

        Example:
            >>> tracker = ProgressTracker(total=10, description="Task")
            >>> for i in range(10):
            ...     do_work()
            ...     tracker.update()
            >>> tracker.finish()
            Task: [████████████████████████████████████████] 100.0% (10/10) ETA: 0s
            Completed!
        """
        # Ensure we show 100% completion
        self.current = self.total
        self._print_progress()
        # Print colored completion message
        print(f"{Fore.GREEN}Completed!{Style.RESET_ALL}")
