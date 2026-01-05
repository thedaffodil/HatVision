#!/usr/bin/env python3
"""
Arabic Calligraphy Extractor - Main Application Module

This is the main entry point for the Arabic Calligraphy Text Extractor application.
It provides a command-line interface for analyzing Arabic calligraphy images and
generating comprehensive Excel reports.

Features:
- Multi-provider support (Anthropic Claude and Google Gemini)
- Batch image processing with progress tracking
- Automatic Quran verse detection and validation
- Professional Excel report generation
- Configurable processing options via CLI and config file

Usage:
    python main.py --input-dir data/input --output-dir data/output
    python main.py -i /path/to/images -o /path/to/output --model gemini-1.5-pro
    python main.py --input-dir data/input --verbose --batch-size 10

Author: HatVision Project
Version: 1.0.0
"""

import os
import sys
import argparse
import time
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed, TimeoutError as FuturesTimeoutError, wait, FIRST_COMPLETED
import threading


def wait_for_futures_with_timeout(futures, timeout=60):
    """
    Wait for futures with a timeout, returning done and pending sets.

    Args:
        futures: Set of futures to wait for
        timeout: Maximum seconds to wait

    Returns:
        tuple: (done_futures, pending_futures)
    """
    if not futures:
        return set(), set()

    done, pending = wait(futures, timeout=timeout, return_when=FIRST_COMPLETED)

    return done, pending


from colorama import Fore, Style

# Import project modules
from claude_api_client import ClaudeAPIClient
from gemini_api_client import GeminiAPIClient
from vertex_ai_client import VertexAIClient
from ollama_client import OllamaClient
from custom_api_client import CustomAPIClient
from image_processor import ImageProcessor
from quran_validator import QuranValidator
from excel_generator import ExcelGenerator
from utils import (
    load_config,
    setup_logging,
    print_banner,
    print_summary,
    validate_model_name,
    validate_api_key,
    get_provider_from_model,
    ensure_dir,
    get_timestamp,
    ProgressTracker
)


class CalligraphyExtractor:
    """
    Main application class for Arabic calligraphy analysis.

    This class orchestrates the entire analysis workflow:
    1. Finding and validating image files
    2. Sending images to AI for analysis
    3. Validating Quran verse identifications
    4. Generating formatted Excel reports

    Attributes:
        verbose (bool): Enable detailed logging output
        model (str): AI model identifier being used
        provider (str): API provider ('anthropic' or 'google')
        ai_client: Configured API client instance
        image_processor: ImageProcessor instance
        quran_validator: QuranValidator instance
        excel_generator: ExcelGenerator instance

    Example:
        >>> extractor = CalligraphyExtractor(
        ...     model="claude-sonnet-4-20250514",
        ...     max_tokens=4000,
        ...     temperature=0.3
        ... )
        >>> report_path = extractor.run("input/", "output/")
    """

    def __init__(
        self,
        model: str,
        max_tokens: int,
        temperature: float,
        verbose: bool = False,
        prompt_language: str = "en",
        provider: str = None,
        gcp_project: str = None,
        gcp_location: str = "us-central1",
        ollama_url: str = None,
        custom_api_url: str = None,
        custom_api_token: str = None
    ):
        """
        Initialize the CalligraphyExtractor with specified configuration.

        Creates instances of all required components including the
        appropriate AI client based on the model provider.

        Args:
            model: AI model identifier (e.g., 'claude-sonnet-4-20250514')
            max_tokens: Maximum tokens for AI response
            temperature: AI creativity level (0-1)
            verbose: Enable detailed console output
            prompt_language: System prompt language ("en" for English, "tr" for Turkish)

        Raises:
            ValueError: If the model provider is not supported
        """
        # Store configuration
        self.verbose = verbose
        self.model = model

        # Determine which provider to use
        # If provider is explicitly set, use it; otherwise infer from model name
        if provider:
            self.provider = provider
        else:
            self.provider = get_provider_from_model(model)

        # Store prompt language setting
        self.prompt_language = prompt_language

        # Store GCP settings for Vertex AI
        self.gcp_project = gcp_project
        self.gcp_location = gcp_location

        # Initialize the appropriate AI client
        if self.provider == "anthropic":
            self.ai_client = ClaudeAPIClient(
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                prompt_language=prompt_language
            )
        elif self.provider == "google":
            self.ai_client = GeminiAPIClient(
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                prompt_language=prompt_language
            )
        elif self.provider == "vertex":
            self.ai_client = VertexAIClient(
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                prompt_language=prompt_language,
                project_id=gcp_project,
                location=gcp_location
            )
        elif self.provider == "ollama":
            self.ai_client = OllamaClient(
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                prompt_language=prompt_language,
                base_url=ollama_url
            )
        elif self.provider == "custom":
            self.ai_client = CustomAPIClient(
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                prompt_language=prompt_language,
                base_url=custom_api_url,
                api_token=custom_api_token
            )
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

        # Initialize helper modules
        self.image_processor = ImageProcessor()   # Handles image file operations
        self.quran_validator = QuranValidator()    # Validates Quran references
        self.excel_generator = ExcelGenerator()    # Creates Excel reports

        # Log initialization details if verbose mode is enabled
        if verbose:
            print(f"{Fore.CYAN}Modules initialized:{Style.RESET_ALL}")
            print(f"   - Provider: {self.provider.upper()}")
            print(f"   - Model: {model}")
            print(f"   - Max Tokens: {max_tokens}")
            print(f"   - Temperature: {temperature}")
            print(f"   - Prompt Language: {prompt_language.upper()}")

    def process_image(self, image_path: str) -> Dict[str, Any]:
        """
        Process a single image through the analysis pipeline.

        Performs the following steps:
        1. Extract image metadata
        2. Validate image file
        3. Send to AI for analysis
        4. Validate any Quran verse identifications
        5. Combine all results

        Args:
            image_path: Path to the image file to analyze

        Returns:
            dict: Processing result with keys:
                - success (bool): Whether processing succeeded
                - error (str|None): Error message if failed
                - data (dict): Analysis results if succeeded
        """
        # Initialize result structure
        result = {
            'success': False,
            'error': None,
            'data': {}
        }

        try:
            # Log start of processing if verbose
            if self.verbose:
                print(f"\n{Fore.YELLOW}Processing: {Path(image_path).name}{Style.RESET_ALL}")

            # Extract image metadata (dimensions, format, etc.)
            metadata = self.image_processor.get_image_metadata(image_path)

            # Validate the image file
            is_valid, error_msg = self.image_processor.validate_image(image_path)
            if not is_valid:
                result['error'] = error_msg
                return result

            # Send image to AI for analysis
            if self.verbose:
                print(f"  Starting {self.provider.upper()} AI analysis...")

            analysis = self.ai_client.analyze_image(image_path, verbose=self.verbose)

            # If AI identified a Quran verse, validate the reference
            if analysis.get('is_quran_verse'):
                surah_name = analysis.get('surah_name')
                verse_number = analysis.get('verse_number')

                # Try to find the surah number from the name
                surah_number = self.quran_validator.parse_surah_name(surah_name) if surah_name else None

                # Perform validation if we have a surah number
                if surah_number:
                    context = self.quran_validator.get_verse_context(surah_number, verse_number)

                    if not context.get('is_valid'):
                        if self.verbose:
                            print(f"  {Fore.YELLOW}Surah information could not be verified{Style.RESET_ALL}")
                    elif context.get('is_common'):
                        if self.verbose:
                            print(f"  {Fore.GREEN}A commonly used verse detected{Style.RESET_ALL}")

            # Extract performance metrics if available
            metrics = analysis.get('_metrics', {})

            # Combine analysis results with image metadata
            result['data'] = {
                # Image identification
                'filename': metadata['filename'],

                # Text extraction results
                'arabic_text': analysis.get('arabic_text', ''),
                'latinized_transcription': analysis.get('latinized_transcription', ''),

                # Translations (Turkish output is preserved from AI)
                'turkish_translation': analysis.get('turkish_translation', ''),
                'english_translation': analysis.get('english_translation', ''),

                # Quran identification
                'is_quran_verse': analysis.get('is_quran_verse', False),
                'surah_name_turkish': analysis.get('surah_name_turkish'),
                'surah_name_english': analysis.get('surah_name_english'),
                'verse_number': analysis.get('verse_number'),

                # Reasoning (Turkish output is preserved from AI)
                'reasoning_turkish': analysis.get('reasoning_turkish', ''),
                'reasoning_english': analysis.get('reasoning_english', ''),

                # Confidence and complexity scores
                'confidence': analysis.get('confidence', 0.0),
                'calligraphy_complexity': analysis.get('calligraphy_complexity', 3),
                'complexity_reasoning': analysis.get('complexity_reasoning', ''),

                # Image metadata
                'format': metadata.get('format', ''),
                'dimensions': metadata.get('dimensions', ''),
                'file_size_kb': metadata.get('file_size_kb', 0),
                'color_mode': metadata.get('color_mode', ''),
                'megapixels': metadata.get('megapixels', 0),
                'aspect_ratio': metadata.get('aspect_ratio', 0),

                # Technical notes (Turkish output is preserved from AI)
                'technical_notes_turkish': analysis.get('technical_notes_turkish', ''),
                'technical_notes_english': analysis.get('technical_notes_english', ''),

                # Processing timestamp
                'processed_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),

                # Performance metrics (for benchmark analysis)
                'processing_time_seconds': metrics.get('processing_time_seconds', 0),
                'prompt_tokens': metrics.get('prompt_tokens', 0),
                'completion_tokens': metrics.get('completion_tokens', 0),
                'total_tokens': metrics.get('total_tokens', 0)
            }

            result['success'] = True

            # Log summary if verbose
            if self.verbose:
                quran_status = "Quran Verse" if result['data']['is_quran_verse'] else "Not a Quran Verse"
                print(f"  {quran_status}")
                if result['data']['is_quran_verse']:
                    surah_turkish = result['data'].get('surah_name_turkish', 'Unknown')
                    verse = result['data'].get('verse_number', '')
                    print(f"  {surah_turkish} - {verse}")

        except Exception as e:
            # Capture any errors that occurred during processing
            result['error'] = str(e)
            if self.verbose:
                print(f"  {Fore.RED}Error: {e}{Style.RESET_ALL}")

        return result

    def process_image_with_retry(
        self,
        image_path: str,
        max_retries: int = 3,
        base_delay: float = 2.0
    ) -> Dict[str, Any]:
        """
        Process a single image with retry mechanism and exponential backoff.

        If the initial processing fails, this method will retry with the same
        provider, using exponentially increasing delays between attempts.

        Args:
            image_path: Path to the image file to analyze
            max_retries: Maximum number of retry attempts (default: 3)
            base_delay: Base delay in seconds for exponential backoff (default: 2.0)

        Returns:
            dict: Processing result with keys:
                - success (bool): Whether processing succeeded
                - error (str|None): Error message if failed after all retries
                - data (dict): Analysis results if succeeded
                - retry_count (int): Number of retries attempted
        """
        last_error = None
        retry_count = 0

        for attempt in range(max_retries + 1):  # +1 for initial attempt
            result = self.process_image(image_path)

            if result['success']:
                result['retry_count'] = retry_count
                return result

            # Store the error for potential logging
            last_error = result['error']
            retry_count = attempt

            # If this wasn't the last attempt, wait with exponential backoff
            if attempt < max_retries:
                # Exponential backoff: base_delay * 2^attempt
                # Example with base_delay=2: 2s, 4s, 8s
                delay = base_delay * (2 ** attempt)

                if self.verbose:
                    print(f"  {Fore.YELLOW}Attempt {attempt + 1} failed. "
                          f"Retrying in {delay:.1f}s... ({max_retries - attempt} retries left){Style.RESET_ALL}")

                time.sleep(delay)

        # All retries exhausted
        return {
            'success': False,
            'error': last_error,
            'data': {},
            'retry_count': retry_count
        }

    def process_batch(
        self,
        image_paths: List[str],
        batch_size: int = 5,
        image_retries: int = 3,
        retry_base_delay: float = 2.0
    ) -> List[Dict[str, Any]]:
        """
        Process multiple images as a batch with retry support.

        Processes images sequentially with progress tracking.
        Failed images are retried with exponential backoff.
        Includes rate limiting delays between batches.

        Args:
            image_paths: List of image file paths to process
            batch_size: Number of images to process before adding
                       a delay (for API rate limiting)
            image_retries: Maximum retry attempts for failed images
            retry_base_delay: Base delay for exponential backoff

        Returns:
            list: List of analysis results for all images
        """
        results = []
        total = len(image_paths)
        retry_stats = {'total_retries': 0, 'images_retried': 0}

        # Announce batch processing start
        print(f"\n{Fore.CYAN}{total} images will be processed{Style.RESET_ALL}")
        if image_retries > 0:
            print(f"{Fore.CYAN}Retry policy: up to {image_retries} retries with exponential backoff{Style.RESET_ALL}\n")
        else:
            print()

        # Initialize progress tracker for non-verbose mode
        progress = ProgressTracker(total, "Processing status")

        # Process each image
        for i, image_path in enumerate(image_paths):
            # Use retry mechanism if enabled
            if image_retries > 0:
                result = self.process_image_with_retry(
                    image_path,
                    max_retries=image_retries,
                    base_delay=retry_base_delay
                )
                # Track retry statistics
                if result.get('retry_count', 0) > 0:
                    retry_stats['total_retries'] += result['retry_count']
                    retry_stats['images_retried'] += 1
            else:
                result = self.process_image(image_path)

            if result['success']:
                # Add successful result to list
                results.append(result['data'])
            else:
                # For failed images, add a placeholder with error information
                retry_info = ""
                if image_retries > 0:
                    retry_info = f" (after {result.get('retry_count', 0)} retries)"

                results.append({
                    'filename': Path(image_path).name,
                    'arabic_text': '',
                    'latinized_transcription': '',
                    'turkish_translation': '',
                    'english_translation': '',
                    'is_quran_verse': False,
                    'surah_name_turkish': None,
                    'surah_name_english': None,
                    'verse_number': None,
                    'reasoning_turkish': f"Processing error{retry_info}: {result['error']}",
                    'reasoning_english': f"Processing error{retry_info}: {result['error']}",
                    'confidence': 0.0,
                    'calligraphy_complexity': 3,
                    'complexity_reasoning': f"Error{retry_info}: {result['error']}",
                    'format': '',
                    'dimensions': '',
                    'file_size_kb': 0,
                    'color_mode': '',
                    'megapixels': 0,
                    'aspect_ratio': 0,
                    'technical_notes_turkish': f"Error{retry_info}: {result['error']}",
                    'technical_notes_english': f"Error{retry_info}: {result['error']}",
                    'processed_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })

            # Update progress bar (only in non-verbose mode)
            if not self.verbose:
                progress.update()

            # Add delay between batches for API rate limiting
            if (i + 1) % batch_size == 0 and (i + 1) < total:
                time.sleep(1)

        # Mark progress as complete
        if not self.verbose:
            progress.finish()

        # Print retry statistics if any retries occurred
        if retry_stats['images_retried'] > 0:
            print(f"\n{Fore.YELLOW}Retry Statistics:{Style.RESET_ALL}")
            print(f"   - Images retried: {retry_stats['images_retried']}")
            print(f"   - Total retries: {retry_stats['total_retries']}")

        return results

    def _process_single_image_parallel(
        self,
        image_path: str,
        image_retries: int,
        retry_base_delay: float
    ) -> Dict[str, Any]:
        """
        Process a single image for parallel execution.

        This method is designed to be called from a ThreadPoolExecutor.
        It wraps the retry mechanism and returns a standardized result.

        Args:
            image_path: Path to the image file
            image_retries: Maximum retry attempts
            retry_base_delay: Base delay for exponential backoff

        Returns:
            dict: Processing result with image_path included
        """
        try:
            if image_retries > 0:
                result = self.process_image_with_retry(
                    image_path,
                    max_retries=image_retries,
                    base_delay=retry_base_delay
                )
            else:
                result = self.process_image(image_path)

            # Include the image path for tracking
            result['image_path'] = image_path

            if self.verbose:
                print(f"  ✅ Image processed successfully: {Path(image_path).name}")

            return result
        except Exception as e:
            if self.verbose:
                print(f"  ❌ Exception in parallel processing: {Path(image_path).name} - {e}")
            # Return error result
            return {
                'success': False,
                'error': str(e),
                'image_path': image_path,
                'retry_count': 0
            }

    def process_batch_parallel(
        self,
        image_paths: List[str],
        max_workers: int = 4,
        image_retries: int = 3,
        retry_base_delay: float = 2.0
    ) -> List[Dict[str, Any]]:
        """
        Process multiple images in parallel using ThreadPoolExecutor.

        Uses concurrent processing to significantly speed up batch operations.
        Each image is processed in a separate thread, with thread-safe progress tracking.

        Args:
            image_paths: List of image file paths to process
            max_workers: Maximum number of parallel workers (default: 4)
            image_retries: Maximum retry attempts for failed images
            retry_base_delay: Base delay for exponential backoff

        Returns:
            list: List of analysis results for all images (in original order)
        """
        results = {}  # Use dict to maintain order by index
        total = len(image_paths)
        retry_stats = {'total_retries': 0, 'images_retried': 0}
        stats_lock = threading.Lock()

        # Announce parallel processing start
        print(f"\n{Fore.CYAN}{total} images will be processed in parallel{Style.RESET_ALL}")
        print(f"{Fore.CYAN}Parallel workers: {max_workers}{Style.RESET_ALL}")
        if image_retries > 0:
            print(f"{Fore.CYAN}Retry policy: up to {image_retries} retries with exponential backoff{Style.RESET_ALL}\n")
        else:
            print()

        # Initialize progress tracker
        progress = ProgressTracker(total, "Processing status")
        progress_state = {'completed_count': 0}  # Use dict for mutable state
        completed_lock = threading.Lock()

        def process_with_tracking(args):
            """Wrapper to process image and track progress."""
            index, image_path = args
            result = self._process_single_image_parallel(
                image_path, image_retries, retry_base_delay
            )
            result['_index'] = index
            return result

        def create_error_result(index, image_path, error_msg):
            """Create a placeholder result for failed/timed-out images."""
            return {
                'filename': Path(image_path).name,
                'arabic_text': '',
                'latinized_transcription': '',
                'turkish_translation': '',
                'english_translation': '',
                'is_quran_verse': False,
                'surah_name_turkish': None,
                'surah_name_english': None,
                'verse_number': None,
                'reasoning_turkish': f"Processing error: {error_msg}",
                'reasoning_english': f"Processing error: {error_msg}",
                'confidence': 0.0,
                'calligraphy_complexity': 3,
                'complexity_reasoning': f"Error: {error_msg}",
                'format': '',
                'dimensions': '',
                'file_size_kb': 0,
                'color_mode': '',
                'megapixels': 0,
                'aspect_ratio': 0,
                'technical_notes_turkish': f"Error: {error_msg}",
                'technical_notes_english': f"Error: {error_msg}",
                'processed_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }

        # Process images in parallel
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_info = {
                executor.submit(process_with_tracking, (i, path)): (i, path)
                for i, path in enumerate(image_paths)
            }

            # Process completed futures as they finish using as_completed
            for future in as_completed(future_to_info.keys()):
                index, image_path = future_to_info[future]

                try:
                    result = future.result()
                    index = result['_index']

                    # Track retry statistics
                    with stats_lock:
                        if result.get('retry_count', 0) > 0:
                            retry_stats['total_retries'] += result['retry_count']
                            retry_stats['images_retried'] += 1

                    # Store result
                    if result['success']:
                        results[index] = result['data']
                    else:
                        retry_info = ""
                        if image_retries > 0:
                            retry_info = f" (after {result.get('retry_count', 0)} retries)"
                        results[index] = create_error_result(
                            index, result['image_path'],
                            f"{result['error']}{retry_info}"
                        )

                except Exception as e:
                    # Handle any errors
                    print(f"\n{Fore.RED}❌ Image #{index + 1} error: {Path(image_path).name} - {e}{Style.RESET_ALL}")
                    results[index] = create_error_result(index, image_path, str(e))

                # Update progress (thread-safe)
                with completed_lock:
                    progress_state['completed_count'] += 1
                    if not self.verbose:
                        progress.update()

        # Mark progress as complete
        if not self.verbose:
            progress.finish()

        # Print retry statistics if any retries occurred
        if retry_stats['images_retried'] > 0:
            print(f"\n{Fore.YELLOW}Retry Statistics:{Style.RESET_ALL}")
            print(f"   - Images retried: {retry_stats['images_retried']}")
            print(f"   - Total retries: {retry_stats['total_retries']}")

        # Convert results dict to ordered list
        return [results[i] for i in range(total)]

    def _get_model_short_name(self) -> str:
        """
        Get a short, filename-safe version of the model name.

        Converts full model names to shorter versions suitable for filenames.
        Examples:
            - claude-sonnet-4-20250514 -> claude-sonnet-4
            - gemini-2.5-pro -> gemini-2.5-pro
            - claude-opus-4-20250514 -> claude-opus-4

        Returns:
            str: Shortened model name for use in filenames
        """
        model = self.model

        # For Claude models, remove the date suffix (e.g., -20250514)
        if model.startswith('claude-'):
            # Pattern: claude-{variant}-{version}-{date}
            # Remove the date part (last segment if it's 8 digits)
            parts = model.split('-')
            if len(parts) >= 4 and parts[-1].isdigit() and len(parts[-1]) == 8:
                return '-'.join(parts[:-1])

        # For Gemini models, keep as is (they're already short)
        return model

    def run(
        self,
        input_dir: str,
        output_dir: str,
        batch_size: int = 5,
        image_retries: int = 3,
        retry_base_delay: float = 2.0,
        parallel: bool = False,
        max_workers: int = 4,
        limit: int = 0
    ) -> str:
        """
        Execute the main processing workflow.

        This is the primary entry point for running the complete
        analysis pipeline:
        1. Find images in input directory
        2. Process all images (with retry support for failures)
        3. Generate Excel report (with model name in filename)
        4. Print summary statistics

        Args:
            input_dir: Directory containing input images
            output_dir: Directory for output Excel report
            batch_size: Number of images per batch
            image_retries: Maximum retry attempts for failed images
            retry_base_delay: Base delay for exponential backoff
            parallel: Enable parallel processing (default: False)
            max_workers: Number of parallel workers (default: 4)
            limit: Maximum number of images to process (0 = no limit)

        Returns:
            str: Path to the generated Excel report

        Raises:
            ValueError: If no valid images found in input directory
        """
        # Record start time for duration calculation
        start_time = time.time()

        # Ensure output directory exists
        ensure_dir(output_dir)

        # Find all valid images in input directory
        print(f"{Fore.CYAN}Scanning for images: {input_dir}{Style.RESET_ALL}")
        image_paths = self.image_processor.find_images(input_dir)

        if not image_paths:
            raise ValueError(f"No valid images found in directory: {input_dir}")

        total_found = len(image_paths)

        # Apply limit if specified
        if limit > 0 and limit < len(image_paths):
            image_paths = image_paths[:limit]
            print(f"{Fore.GREEN}{total_found} images found, processing first {limit}{Style.RESET_ALL}")
        else:
            print(f"{Fore.GREEN}{total_found} images found{Style.RESET_ALL}")

        # Display batch information summary
        batch_info = self.image_processor.get_batch_info(image_paths)
        print(f"\nBatch Information:")
        print(f"   - Total Size       : {batch_info['total_size_mb']} MB")
        print(f"   - Average Resolution: {batch_info['average_resolution']}")
        print(f"   - Formats          : {batch_info['formats']}")

        # Process all images (parallel or sequential)
        if parallel:
            results = self.process_batch_parallel(
                image_paths,
                max_workers=max_workers,
                image_retries=image_retries,
                retry_base_delay=retry_base_delay
            )
        else:
            results = self.process_batch(
                image_paths,
                batch_size=batch_size,
                image_retries=image_retries,
                retry_base_delay=retry_base_delay
            )

        # Generate Excel report with model name in filename
        print(f"\n{Fore.CYAN}Generating Excel report...{Style.RESET_ALL}")

        timestamp = get_timestamp()
        model_short = self._get_model_short_name()
        output_filename = f"arabic_calligraphy_analysis_{model_short}_{timestamp}.xlsx"
        output_path = Path(output_dir) / output_filename

        excel_path = self.excel_generator.create_report(
            data=results,
            output_path=str(output_path),
            sheet_name="Analysis Results"
        )

        # Calculate and display statistics
        duration = time.time() - start_time
        successful = sum(1 for r in results if r.get('arabic_text'))
        failed = len(results) - successful

        # Print final summary
        print_summary(
            total_images=len(image_paths),
            successful=successful,
            failed=failed,
            duration_seconds=duration,
            output_file=excel_path
        )

        return excel_path

    def run_resume(
        self,
        input_dir: str,
        excel_path: str,
        batch_size: int = 5,
        image_retries: int = 3,
        retry_base_delay: float = 2.0,
        parallel: bool = False,
        max_workers: int = 4
    ) -> str:
        """
        Resume processing by finding unprocessed images and adding them to the Excel.

        Reads the existing Excel file to find which images have been processed,
        then processes only the remaining images and appends them.

        Args:
            input_dir: Directory containing input images
            excel_path: Path to existing Excel file to resume
            batch_size: Number of images per batch
            image_retries: Maximum retry attempts for failed images
            retry_base_delay: Base delay for exponential backoff
            parallel: Enable parallel processing
            max_workers: Number of parallel workers

        Returns:
            str: Path to the updated Excel file
        """
        start_time = time.time()

        # Read existing Excel to get processed filenames
        print(f"{Fore.CYAN}Reading existing Excel: {excel_path}{Style.RESET_ALL}")
        _, processed_filenames = self.excel_generator.read_existing_report(excel_path)
        print(f"{Fore.GREEN}{len(processed_filenames)} images already processed{Style.RESET_ALL}")

        # Find all images in input directory
        print(f"{Fore.CYAN}Scanning for images: {input_dir}{Style.RESET_ALL}")
        all_image_paths = self.image_processor.find_images(input_dir)

        if not all_image_paths:
            raise ValueError(f"No valid images found in directory: {input_dir}")

        # Filter out already processed images
        unprocessed_paths = [
            p for p in all_image_paths
            if Path(p).name not in processed_filenames
        ]

        if not unprocessed_paths:
            print(f"{Fore.GREEN}All images have already been processed!{Style.RESET_ALL}")
            return excel_path

        print(f"{Fore.YELLOW}{len(unprocessed_paths)} unprocessed images found{Style.RESET_ALL}")

        # Process unprocessed images
        if parallel:
            results = self.process_batch_parallel(
                unprocessed_paths,
                max_workers=max_workers,
                image_retries=image_retries,
                retry_base_delay=retry_base_delay
            )
        else:
            results = self.process_batch(
                unprocessed_paths,
                batch_size=batch_size,
                image_retries=image_retries,
                retry_base_delay=retry_base_delay
            )

        # Append new results to Excel
        print(f"\n{Fore.CYAN}Appending {len(results)} new records to Excel...{Style.RESET_ALL}")
        appended = self.excel_generator.append_records(excel_path, results)

        # Calculate statistics
        duration = time.time() - start_time
        successful = sum(1 for r in results if r.get('arabic_text'))
        failed = len(results) - successful

        print(f"\n{Fore.GREEN}Resume completed!{Style.RESET_ALL}")
        print(f"   - New images processed: {len(results)}")
        print(f"   - Successful: {successful}")
        print(f"   - Failed: {failed}")
        print(f"   - Duration: {duration:.1f}s")
        print(f"   - Excel: {excel_path}")

        return excel_path

    def run_retry_errors(
        self,
        excel_path: str,
        input_dir: str,
        image_retries: int = 3,
        retry_base_delay: float = 2.0,
        parallel: bool = False,
        max_workers: int = 4
    ) -> Tuple[str, int]:
        """
        Retry processing for records that have errors.

        Reads the Excel file, finds records with processing errors,
        re-processes those images, and updates the Excel.

        Args:
            excel_path: Path to existing Excel file
            input_dir: Directory containing input images
            image_retries: Maximum retry attempts for failed images
            retry_base_delay: Base delay for exponential backoff
            parallel: Enable parallel processing
            max_workers: Number of parallel workers

        Returns:
            Tuple of (excel_path, number of records updated)
        """
        start_time = time.time()

        # Get error records
        print(f"{Fore.CYAN}Reading error records from: {excel_path}{Style.RESET_ALL}")
        error_records = self.excel_generator.get_error_records(excel_path)

        if not error_records:
            print(f"{Fore.GREEN}No error records found!{Style.RESET_ALL}")
            return excel_path, 0

        print(f"{Fore.YELLOW}{len(error_records)} error records found{Style.RESET_ALL}")

        # Find image paths for error records
        image_paths_map = {}  # filename -> full path
        all_images = self.image_processor.find_images(input_dir)
        for img_path in all_images:
            image_paths_map[Path(img_path).name] = img_path

        # Build list of valid records to process
        records_to_process = []
        for record in error_records:
            filename = record.get('filename')
            if filename not in image_paths_map:
                print(f"{Fore.RED}Image not found: {filename}{Style.RESET_ALL}")
                continue
            record['_image_path'] = image_paths_map[filename]
            records_to_process.append(record)

        if not records_to_process:
            print(f"{Fore.RED}No valid images found to retry!{Style.RESET_ALL}")
            return excel_path, 0

        updated_count = 0

        if parallel and len(records_to_process) > 1:
            # Parallel processing
            print(f"{Fore.CYAN}Processing {len(records_to_process)} error records in parallel (workers: {max_workers}){Style.RESET_ALL}")

            progress = ProgressTracker(len(records_to_process), "Retry progress")
            results_map = {}  # row_number -> result
            results_lock = threading.Lock()

            def process_error_record(record):
                """Process a single error record."""
                filename = record.get('filename')
                row_number = record.get('_row_number')
                image_path = record.get('_image_path')

                if image_retries > 0:
                    result = self.process_image_with_retry(
                        image_path,
                        max_retries=image_retries,
                        base_delay=retry_base_delay
                    )
                else:
                    result = self.process_image(image_path)

                return {
                    'row_number': row_number,
                    'filename': filename,
                    'result': result
                }

            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                future_to_record = {
                    executor.submit(process_error_record, record): record
                    for record in records_to_process
                }

                for future in as_completed(future_to_record.keys()):
                    try:
                        processed = future.result()
                        row_number = processed['row_number']
                        filename = processed['filename']
                        result = processed['result']

                        with results_lock:
                            results_map[row_number] = {
                                'filename': filename,
                                'result': result
                            }

                        if not self.verbose:
                            progress.update()

                    except Exception as e:
                        record = future_to_record[future]
                        print(f"\n{Fore.RED}❌ Exception processing {record.get('filename')}: {e}{Style.RESET_ALL}")
                        if not self.verbose:
                            progress.update()

            if not self.verbose:
                progress.finish()

            # Update Excel with results (sequential to avoid file conflicts)
            print(f"\n{Fore.CYAN}Updating Excel with results...{Style.RESET_ALL}")
            for row_number, data in sorted(results_map.items()):
                filename = data['filename']
                result = data['result']

                if result['success']:
                    self.excel_generator.update_record(excel_path, row_number, result['data'])
                    updated_count += 1
                    if self.verbose:
                        print(f"  {Fore.GREEN}✓ {filename} updated{Style.RESET_ALL}")
                else:
                    if self.verbose:
                        print(f"  {Fore.RED}✗ {filename} still failed: {result['error']}{Style.RESET_ALL}")

        else:
            # Sequential processing
            for record in records_to_process:
                filename = record.get('filename')
                row_number = record.get('_row_number')
                image_path = record.get('_image_path')

                print(f"{Fore.YELLOW}Retrying: {filename}{Style.RESET_ALL}")

                # Re-process the image
                if image_retries > 0:
                    result = self.process_image_with_retry(
                        image_path,
                        max_retries=image_retries,
                        base_delay=retry_base_delay
                    )
                else:
                    result = self.process_image(image_path)

                if result['success']:
                    # Update the record in Excel
                    self.excel_generator.update_record(excel_path, row_number, result['data'])
                    updated_count += 1
                    print(f"  {Fore.GREEN}✓ Updated successfully{Style.RESET_ALL}")
                else:
                    print(f"  {Fore.RED}✗ Still failed: {result['error']}{Style.RESET_ALL}")

        duration = time.time() - start_time
        print(f"\n{Fore.GREEN}Retry errors completed!{Style.RESET_ALL}")
        print(f"   - Total error records: {len(error_records)}")
        print(f"   - Successfully updated: {updated_count}")
        print(f"   - Duration: {duration:.1f}s")

        return excel_path, updated_count

    def run_retry_incomplete(
        self,
        excel_path: str,
        input_dir: str,
        image_retries: int = 3,
        retry_base_delay: float = 2.0,
        parallel: bool = False,
        max_workers: int = 4
    ) -> Tuple[str, int]:
        """
        Retry processing for records that have incomplete data.

        Reads the Excel file, finds records with empty columns,
        re-processes those images, and updates the Excel.

        Args:
            excel_path: Path to existing Excel file
            input_dir: Directory containing input images
            image_retries: Maximum retry attempts for failed images
            retry_base_delay: Base delay for exponential backoff
            parallel: Enable parallel processing
            max_workers: Number of parallel workers

        Returns:
            Tuple of (excel_path, number of records updated)
        """
        start_time = time.time()

        # Get incomplete records
        print(f"{Fore.CYAN}Reading incomplete records from: {excel_path}{Style.RESET_ALL}")
        incomplete_records = self.excel_generator.get_incomplete_records(excel_path)

        if not incomplete_records:
            print(f"{Fore.GREEN}No incomplete records found!{Style.RESET_ALL}")
            return excel_path, 0

        print(f"{Fore.YELLOW}{len(incomplete_records)} incomplete records found{Style.RESET_ALL}")

        # Find image paths for incomplete records
        image_paths_map = {}  # filename -> full path
        all_images = self.image_processor.find_images(input_dir)
        for img_path in all_images:
            image_paths_map[Path(img_path).name] = img_path

        # Build list of valid records to process
        records_to_process = []
        for record in incomplete_records:
            filename = record.get('filename')
            if filename not in image_paths_map:
                print(f"{Fore.RED}Image not found: {filename}{Style.RESET_ALL}")
                continue
            record['_image_path'] = image_paths_map[filename]
            records_to_process.append(record)

        if not records_to_process:
            print(f"{Fore.RED}No valid images found to retry!{Style.RESET_ALL}")
            return excel_path, 0

        updated_count = 0

        if parallel and len(records_to_process) > 1:
            # Parallel processing
            print(f"{Fore.CYAN}Processing {len(records_to_process)} incomplete records in parallel (workers: {max_workers}){Style.RESET_ALL}")

            progress = ProgressTracker(len(records_to_process), "Retry progress")
            results_map = {}  # row_number -> result
            results_lock = threading.Lock()

            def process_incomplete_record(record):
                """Process a single incomplete record."""
                filename = record.get('filename')
                row_number = record.get('_row_number')
                image_path = record.get('_image_path')

                if image_retries > 0:
                    result = self.process_image_with_retry(
                        image_path,
                        max_retries=image_retries,
                        base_delay=retry_base_delay
                    )
                else:
                    result = self.process_image(image_path)

                return {
                    'row_number': row_number,
                    'filename': filename,
                    'result': result
                }

            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                future_to_record = {
                    executor.submit(process_incomplete_record, record): record
                    for record in records_to_process
                }

                for future in as_completed(future_to_record.keys()):
                    try:
                        processed = future.result()
                        row_number = processed['row_number']
                        filename = processed['filename']
                        result = processed['result']

                        with results_lock:
                            results_map[row_number] = {
                                'filename': filename,
                                'result': result
                            }

                        if not self.verbose:
                            progress.update()

                    except Exception as e:
                        record = future_to_record[future]
                        print(f"\n{Fore.RED}❌ Exception processing {record.get('filename')}: {e}{Style.RESET_ALL}")
                        if not self.verbose:
                            progress.update()

            if not self.verbose:
                progress.finish()

            # Update Excel with results (sequential to avoid file conflicts)
            print(f"\n{Fore.CYAN}Updating Excel with results...{Style.RESET_ALL}")
            for row_number, data in sorted(results_map.items()):
                filename = data['filename']
                result = data['result']

                if result['success']:
                    self.excel_generator.update_record(excel_path, row_number, result['data'])
                    updated_count += 1
                    if self.verbose:
                        print(f"  {Fore.GREEN}✓ {filename} updated{Style.RESET_ALL}")
                else:
                    if self.verbose:
                        print(f"  {Fore.RED}✗ {filename} still failed: {result['error']}{Style.RESET_ALL}")

        else:
            # Sequential processing
            for record in records_to_process:
                filename = record.get('filename')
                row_number = record.get('_row_number')
                image_path = record.get('_image_path')

                print(f"{Fore.YELLOW}Retrying: {filename}{Style.RESET_ALL}")

                # Re-process the image
                if image_retries > 0:
                    result = self.process_image_with_retry(
                        image_path,
                        max_retries=image_retries,
                        base_delay=retry_base_delay
                    )
                else:
                    result = self.process_image(image_path)

                if result['success']:
                    # Update the record in Excel
                    self.excel_generator.update_record(excel_path, row_number, result['data'])
                    updated_count += 1
                    print(f"  {Fore.GREEN}✓ Updated successfully{Style.RESET_ALL}")
                else:
                    print(f"  {Fore.RED}✗ Still failed: {result['error']}{Style.RESET_ALL}")

        duration = time.time() - start_time
        print(f"\n{Fore.GREEN}Retry incomplete completed!{Style.RESET_ALL}")
        print(f"   - Total incomplete records: {len(incomplete_records)}")
        print(f"   - Successfully updated: {updated_count}")
        print(f"   - Duration: {duration:.1f}s")

        return excel_path, updated_count


def main():
    """
    Main entry point for the command-line application.

    Parses command-line arguments, validates configuration,
    and runs the calligraphy extraction workflow.
    """
    # Create argument parser with description and examples
    parser = argparse.ArgumentParser(
        description='Arabic Calligraphy Text Extractor - AI-powered visual analysis tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --input-dir data/input
  %(prog)s -i /path/to/images -o /path/to/output --model claude-opus-4-20250514
  %(prog)s --input-dir data/input --verbose --batch-size 10
        """
    )

    # Input directory argument
    parser.add_argument(
        '--input-dir', '-i',
        type=str,
        default='data/input',
        help='Folder containing image files (default: data/input)'
    )

    # Output directory argument
    parser.add_argument(
        '--output-dir', '-o',
        type=str,
        default='data/output',
        help='Folder where Excel output will be saved (default: data/output)'
    )

    # Provider selection argument
    parser.add_argument(
        '--provider',
        type=str,
        choices=['anthropic', 'google', 'vertex', 'ollama', 'custom'],
        help='API provider: anthropic (Claude), google (Gemini AI Studio), vertex (Vertex AI), ollama (local), custom (self-hosted). Auto-detected from model if not specified.'
    )

    # Model selection argument
    parser.add_argument(
        '--model', '-m',
        type=str,
        default='claude-sonnet-4-20250514',
        help='AI model to use. For Ollama, use model names like llava:13b, llama3.2-vision:11b (default: claude-sonnet-4-20250514)'
    )

    # GCP Project ID for Vertex AI
    parser.add_argument(
        '--gcp-project',
        type=str,
        help='GCP Project ID (required for Vertex AI provider)'
    )

    # GCP Location for Vertex AI
    parser.add_argument(
        '--gcp-location',
        type=str,
        default='us-central1',
        help='GCP region for Vertex AI (default: us-central1)'
    )

    # Ollama base URL
    parser.add_argument(
        '--ollama-url',
        type=str,
        default='http://localhost:11434',
        help='Ollama API base URL (default: http://localhost:11434)'
    )

    # Custom API URL
    parser.add_argument(
        '--custom-api-url',
        type=str,
        help='Custom API endpoint URL (can also be set via CUSTOM_API_URL env var)'
    )

    # Custom API Token
    parser.add_argument(
        '--custom-api-token',
        type=str,
        help='Custom API bearer token (can also be set via CUSTOM_API_TOKEN env var)'
    )

    # Custom API Environment (test or prod)
    parser.add_argument(
        '--custom-env',
        type=str,
        default='test',
        choices=['test', 'prod'],
        help='Custom API environment: "test" (default) or "prod"'
    )

    # Max tokens argument
    parser.add_argument(
        '--max-tokens', '-t',
        type=int,
        default=4000,
        help='Maximum number of tokens (default: 4000)'
    )

    # Batch size argument
    parser.add_argument(
        '--batch-size', '-b',
        type=int,
        default=5,
        help='Number of images to process at once (default: 5)'
    )

    # Temperature argument
    parser.add_argument(
        '--temperature',
        type=float,
        default=0.3,
        help='Model temperature (0-1, default: 0.3)'
    )

    # Config file argument
    parser.add_argument(
        '--config', '-c',
        type=str,
        default='config.yaml',
        help='Configuration file path (default: config.yaml)'
    )

    # Verbose mode argument
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable detailed log output'
    )

    # Prompt language argument
    parser.add_argument(
        '--prompt-language', '-p',
        type=str,
        default='en',
        choices=['en', 'tr'],
        help='System prompt language: "en" for English (default), "tr" for Turkish'
    )

    # Image retry arguments
    parser.add_argument(
        '--image-retries', '-r',
        type=int,
        default=3,
        help='Maximum retry attempts for failed images (default: 3, use 0 to disable)'
    )

    parser.add_argument(
        '--retry-base-delay',
        type=float,
        default=2.0,
        help='Base delay in seconds for exponential backoff (default: 2.0)'
    )

    # Parallel processing arguments
    parser.add_argument(
        '--parallel', '-P',
        action='store_true',
        help='Enable parallel processing for faster batch operations'
    )

    parser.add_argument(
        '--workers', '-w',
        type=int,
        default=4,
        help='Number of parallel workers (default: 4, only used with --parallel)'
    )

    # Limit number of files to process
    parser.add_argument(
        '--limit', '-l',
        type=int,
        default=0,
        help='Limit number of images to process (default: 0 = no limit, process all)'
    )

    # Resume/Retry arguments
    parser.add_argument(
        '--resume',
        type=str,
        metavar='EXCEL_FILE',
        help='Resume processing: read existing Excel file and process only unprocessed images'
    )

    parser.add_argument(
        '--retry-errors',
        type=str,
        metavar='EXCEL_FILE',
        help='Retry processing for records with errors in the specified Excel file'
    )

    parser.add_argument(
        '--retry-incomplete',
        type=str,
        metavar='EXCEL_FILE',
        help='Retry processing for records with incomplete data (empty columns) in the specified Excel file'
    )

    # Version argument
    parser.add_argument(
        '--version',
        action='version',
        version='%(prog)s 2.1.0'
    )

    # Parse command-line arguments
    args = parser.parse_args()

    # Display application banner
    print_banner()

    # Load configuration from file
    config = load_config(args.config)

    # Determine which provider to use
    # Priority: --provider argument > auto-detect from model name
    if args.provider:
        provider = args.provider
    else:
        provider = get_provider_from_model(args.model)

    # Validate API key/credentials for the selected provider
    if provider == "anthropic":
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not validate_api_key(api_key):
            print(f"{Fore.RED}ERROR: ANTHROPIC_API_KEY not found or invalid.{Style.RESET_ALL}")
            print(f"\n{Fore.YELLOW}Please create a .env file and add your API key:{Style.RESET_ALL}")
            print(f"   1. Copy .env.example file to .env")
            print(f"   2. Edit the ANTHROPIC_API_KEY=your_key_here line")
            print(f"   3. Get your API key from https://console.anthropic.com/settings/keys")
            sys.exit(1)
    elif provider == "google":
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key or not GeminiAPIClient.validate_api_key(api_key):
            print(f"{Fore.RED}ERROR: GOOGLE_API_KEY not found or invalid.{Style.RESET_ALL}")
            print(f"\n{Fore.YELLOW}Please create a .env file and add your Google API key:{Style.RESET_ALL}")
            print(f"   1. Copy .env.example file to .env")
            print(f"   2. Edit the GOOGLE_API_KEY=your_key_here line")
            print(f"   3. Get your API key from https://makersuite.google.com/app/apikey")
            sys.exit(1)
    elif provider == "vertex":
        # Vertex AI uses GCP credentials (service account or ADC)
        gcp_project = args.gcp_project or os.getenv('VERTEX_PROJECT_ID')
        if not gcp_project:
            print(f"{Fore.RED}ERROR: GCP Project ID not found.{Style.RESET_ALL}")
            print(f"\n{Fore.YELLOW}For Vertex AI, you need:{Style.RESET_ALL}")
            print(f"   1. Set --gcp-project parameter, OR")
            print(f"   2. Set VERTEX_PROJECT_ID in .env file")
            print(f"\n{Fore.YELLOW}Also ensure you have authenticated:{Style.RESET_ALL}")
            print(f"   - Run: gcloud auth application-default login")
            print(f"   - Or set GOOGLE_APPLICATION_CREDENTIALS to service account key")
            sys.exit(1)
        # Update args with resolved project ID
        args.gcp_project = gcp_project
        print(f"{Fore.CYAN}Using Vertex AI with project: {gcp_project}{Style.RESET_ALL}")
    elif provider == "ollama":
        # Ollama runs locally, no API key needed
        ollama_url = args.ollama_url or os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
        args.ollama_url = ollama_url
        print(f"{Fore.CYAN}Using Ollama at: {ollama_url}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}Model: {args.model}{Style.RESET_ALL}")
    elif provider == "custom":
        # Custom self-hosted API - select environment (test or prod)
        custom_env = args.custom_env  # 'test' or 'prod'

        # If custom-api-url is provided directly, use it; otherwise select based on environment
        if args.custom_api_url:
            custom_api_url = args.custom_api_url
        else:
            if custom_env == 'prod':
                custom_api_url = os.getenv('CUSTOM_API_BASE_URL_PROD')
            else:
                custom_api_url = os.getenv('CUSTOM_API_BASE_URL_TEST')

        custom_api_token = args.custom_api_token or os.getenv('CUSTOM_API_TOKEN')

        if not custom_api_url:
            env_var_name = 'CUSTOM_API_BASE_URL_PROD' if custom_env == 'prod' else 'CUSTOM_API_BASE_URL_TEST'
            print(f"{Fore.RED}ERROR: Custom API Base URL not found for {custom_env} environment.{Style.RESET_ALL}")
            print(f"\n{Fore.YELLOW}For custom provider, you need:{Style.RESET_ALL}")
            print(f"   1. Set --custom-api-url parameter, OR")
            print(f"   2. Set {env_var_name} in .env file")
            sys.exit(1)

        if not custom_api_token:
            print(f"{Fore.RED}ERROR: Custom API token not found.{Style.RESET_ALL}")
            print(f"\n{Fore.YELLOW}For custom provider, you need:{Style.RESET_ALL}")
            print(f"   1. Set --custom-api-token parameter, OR")
            print(f"   2. Set CUSTOM_API_TOKEN in .env file")
            sys.exit(1)

        args.custom_api_url = custom_api_url
        args.custom_api_token = custom_api_token
        print(f"{Fore.CYAN}Using Custom API ({custom_env.upper()}): {custom_api_url}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}Model: {args.model}{Style.RESET_ALL}")
    else:
        print(f"{Fore.RED}Unknown provider: {provider}{Style.RESET_ALL}")
        sys.exit(1)

    # Validate model name (skip for custom and ollama providers - they accept any model)
    if provider not in ("custom", "ollama") and not validate_model_name(args.model):
        print(f"{Fore.RED}Invalid model: {args.model}{Style.RESET_ALL}")
        sys.exit(1)

    try:
        # Initialize the CalligraphyExtractor
        extractor = CalligraphyExtractor(
            model=args.model,
            max_tokens=args.max_tokens,
            temperature=args.temperature,
            verbose=args.verbose,
            prompt_language=args.prompt_language,
            provider=provider,
            gcp_project=args.gcp_project,
            gcp_location=args.gcp_location,
            ollama_url=getattr(args, 'ollama_url', None),
            custom_api_url=getattr(args, 'custom_api_url', None),
            custom_api_token=getattr(args, 'custom_api_token', None)
        )

        # Test API connection before processing
        print(f"\n{Fore.CYAN}Testing {extractor.provider.upper()} API connection...{Style.RESET_ALL}")
        if not extractor.ai_client.test_connection():
            print(f"{Fore.RED}API connection failed{Style.RESET_ALL}")
            sys.exit(1)
        print(f"{Fore.GREEN}API connection successful{Style.RESET_ALL}")

        # Determine which mode to run
        has_resume = args.resume is not None
        has_retry_errors = args.retry_errors is not None
        has_retry_incomplete = args.retry_incomplete is not None

        if has_resume or has_retry_errors or has_retry_incomplete:
            # Resume/Retry modes - process existing Excel file

            # Run resume if specified
            if has_resume:
                print(f"\n{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}RESUME MODE{Style.RESET_ALL}")
                print(f"{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
                extractor.run_resume(
                    input_dir=args.input_dir,
                    excel_path=args.resume,
                    batch_size=args.batch_size,
                    image_retries=args.image_retries,
                    retry_base_delay=args.retry_base_delay,
                    parallel=args.parallel,
                    max_workers=args.workers
                )

            # Run retry-errors if specified
            if has_retry_errors:
                print(f"\n{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}RETRY ERRORS MODE{Style.RESET_ALL}")
                print(f"{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
                extractor.run_retry_errors(
                    excel_path=args.retry_errors,
                    input_dir=args.input_dir,
                    image_retries=args.image_retries,
                    retry_base_delay=args.retry_base_delay,
                    parallel=args.parallel,
                    max_workers=args.workers
                )

            # Run retry-incomplete if specified
            if has_retry_incomplete:
                print(f"\n{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}RETRY INCOMPLETE MODE{Style.RESET_ALL}")
                print(f"{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
                extractor.run_retry_incomplete(
                    excel_path=args.retry_incomplete,
                    input_dir=args.input_dir,
                    image_retries=args.image_retries,
                    retry_base_delay=args.retry_base_delay,
                    parallel=args.parallel,
                    max_workers=args.workers
                )

            print(f"\n{Fore.GREEN}All operations completed successfully!{Style.RESET_ALL}")

        else:
            # Normal mode - fresh processing
            output_file = extractor.run(
                input_dir=args.input_dir,
                output_dir=args.output_dir,
                batch_size=args.batch_size,
                image_retries=args.image_retries,
                retry_base_delay=args.retry_base_delay,
                parallel=args.parallel,
                max_workers=args.workers,
                limit=args.limit
            )

            # Print success message
            print(f"\n{Fore.GREEN}Processing completed successfully!{Style.RESET_ALL}")
            print(f"{Fore.CYAN}Report: {output_file}{Style.RESET_ALL}")

    except KeyboardInterrupt:
        # Handle user cancellation gracefully
        print(f"\n\n{Fore.YELLOW}Processing cancelled by user{Style.RESET_ALL}")
        sys.exit(0)
    except Exception as e:
        # Handle unexpected errors
        print(f"\n{Fore.RED}ERROR: {e}{Style.RESET_ALL}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


# Entry point when script is run directly
if __name__ == '__main__':
    main()
