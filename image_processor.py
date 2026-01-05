"""
Image Processor Module for Arabic Calligraphy Extractor
========================================================

This module provides image processing functionality for the Arabic Calligraphy
Extractor application. It handles:

- Image file discovery and validation
- Metadata extraction (dimensions, format, EXIF data)
- Image resizing for API compatibility
- Thumbnail generation for previews
- Batch processing utilities

The ImageProcessor class serves as the central component for all image-related
operations before sending images to AI APIs for analysis.

Key Features:
    - Supports multiple image formats (JPEG, PNG, WebP, GIF, BMP, TIFF)
    - Automatic file size validation
    - Intelligent resizing with aspect ratio preservation
    - Comprehensive metadata extraction including EXIF
    - Batch information aggregation

Dependencies:
    - os: Operating system interface
    - pathlib: Object-oriented filesystem paths
    - typing: Type hints for better code documentation
    - datetime: Date and time operations
    - PIL (Pillow): Python Imaging Library for image manipulation

Author: HatVision Project
Version: 1.0.0
"""

import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
from PIL import Image
import io


class ImageProcessor:
    """
    A class for processing image files and extracting metadata.

    This class provides comprehensive image handling capabilities including
    file discovery, validation, metadata extraction, resizing, and thumbnail
    generation. It's designed to prepare images for submission to AI APIs
    while managing file size and dimension constraints.

    The processor is configured with supported formats and size limits,
    and provides methods for both individual image processing and batch
    operations.

    Attributes:
        supported_formats (List[str]): List of accepted file extensions.
        max_size_mb (float): Maximum allowed file size in megabytes.
        resize_large (bool): Whether to automatically resize large images.
        max_dimension (int): Maximum width or height in pixels for resizing.

    Example:
        >>> processor = ImageProcessor(max_size_mb=5.0, max_dimension=1024)
        >>> images = processor.find_images("/path/to/images")
        >>> for img in images:
        ...     metadata = processor.get_image_metadata(img)
        ...     print(f"{metadata['filename']}: {metadata['dimensions']}")

    Configuration:
        The processor can be customized through constructor parameters:
        - supported_formats: Control which file types are accepted
        - max_size_mb: Set file size limits for processing
        - resize_large: Enable/disable automatic resizing
        - max_dimension: Set maximum dimension for resized images
    """

    def __init__(
        self,
        supported_formats: List[str] = None,
        max_size_mb: float = 10.0,
        resize_large: bool = True,
        max_dimension: int = 2048
    ):
        """
        Initializes the ImageProcessor with configuration options.

        This constructor sets up the processor with format support, size limits,
        and resizing preferences. Default values are suitable for most use cases
        with AI vision APIs.

        Args:
            supported_formats: List of file extensions to accept (with leading dot).
                             Defaults to common image formats:
                             ['.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp', '.tiff']
            max_size_mb: Maximum file size in megabytes. Files larger than this
                        will be skipped during discovery. Default: 10.0 MB.
            resize_large: If True, images exceeding max_dimension will be resized
                         while maintaining aspect ratio. Default: True.
            max_dimension: Maximum width or height in pixels. Images larger than
                          this will be resized if resize_large is True. Default: 2048.

        Example:
            >>> # Default configuration
            >>> processor = ImageProcessor()

            >>> # Custom configuration for smaller images
            >>> processor = ImageProcessor(
            ...     max_size_mb=5.0,
            ...     max_dimension=1024,
            ...     supported_formats=['.jpg', '.png']
            ... )

        Note:
            The default max_dimension of 2048 pixels is chosen to balance image
            quality with API processing requirements. Many AI vision APIs have
            their own size limits.
        """
        # Set supported formats, defaulting to common image types
        # The formats include leading dots for easy matching with Path.suffix
        self.supported_formats = supported_formats or [
            '.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp', '.tiff'
        ]

        # File size limit in megabytes for filtering during discovery
        self.max_size_mb = max_size_mb

        # Resizing configuration
        self.resize_large = resize_large
        self.max_dimension = max_dimension

    def find_images(self, directory: str) -> List[str]:
        """
        Discovers all valid image files in the specified directory.

        This method scans a directory for image files matching the supported
        formats and within the size limit. Files are validated for format
        and size before being included in the result.

        The method only searches the immediate directory - it does not
        recurse into subdirectories. Files that exceed the size limit
        are reported to the console but not included.

        Args:
            directory: Path to the directory to search for images.
                      Must be an existing directory.

        Returns:
            List[str]: Sorted list of absolute paths to valid image files.
                      Sorting is alphabetical by filename.

        Raises:
            FileNotFoundError: If the specified directory doesn't exist.
            NotADirectoryError: If the path exists but is not a directory.

        Example:
            >>> processor = ImageProcessor()
            >>> images = processor.find_images("/home/user/photos")
            >>> print(f"Found {len(images)} images")
            Found 25 images

            >>> for img_path in images[:3]:
            ...     print(img_path)
            /home/user/photos/calligraphy_001.jpg
            /home/user/photos/calligraphy_002.jpg
            /home/user/photos/calligraphy_003.png

        Note:
            Files with unsupported formats are silently skipped.
            Files exceeding size limit print a warning message.
        """
        # Convert to Path object for easier manipulation
        directory_path = Path(directory)

        # Validate that the directory exists
        if not directory_path.exists():
            raise FileNotFoundError(f"Directory not found: {directory}")

        # Validate that it's actually a directory
        if not directory_path.is_dir():
            raise NotADirectoryError(f"Not a valid directory: {directory}")

        # List to collect valid image paths
        image_files = []

        # Iterate through all items in the directory
        for file_path in directory_path.iterdir():
            # Skip directories, only process files
            if file_path.is_file():
                # Check if file extension matches supported formats
                # Using .lower() ensures case-insensitive matching
                if file_path.suffix.lower() in self.supported_formats:
                    # Calculate file size in megabytes
                    file_size_mb = file_path.stat().st_size / (1024 * 1024)

                    # Check against size limit
                    if file_size_mb <= self.max_size_mb:
                        # Add absolute path as string to the list
                        image_files.append(str(file_path))
                    else:
                        # Warn about skipped large files
                        print(f"File too large ({file_size_mb:.2f} MB), skipping: {file_path.name}")

        # Return sorted list for consistent ordering
        return sorted(image_files)

    def get_image_metadata(self, image_path: str) -> Dict[str, Any]:
        """
        Extracts comprehensive metadata from an image file.

        This method reads an image file and extracts various metadata including
        dimensions, file size, format, color mode, and EXIF data when available.
        It provides all information needed for logging and reporting purposes.

        The method handles errors gracefully, returning a partial metadata
        dictionary with error information if the image cannot be processed.

        Args:
            image_path: Absolute or relative path to the image file.

        Returns:
            Dict[str, Any]: Dictionary containing the following keys:
                - filename (str): Name of the file without directory path
                - file_extension (str): File extension in lowercase
                - file_size_kb (float): File size in kilobytes (rounded to 2 decimals)
                - width (int): Image width in pixels
                - height (int): Image height in pixels
                - dimensions (str): Formatted as "WIDTHxHEIGHT"
                - color_mode (str): Color mode (e.g., 'RGB', 'RGBA', 'L')
                - format (str): Image format (e.g., 'JPEG', 'PNG')
                - megapixels (float): Total megapixels (rounded to 2 decimals)
                - aspect_ratio (float): Width/Height ratio (rounded to 2 decimals)
                - created_date (str): File creation timestamp
                - modified_date (str): File modification timestamp
                - has_exif (bool): Whether EXIF data is present
                - full_path (str): Absolute path to the file
                - error (str, optional): Error message if processing failed

        Example:
            >>> processor = ImageProcessor()
            >>> metadata = processor.get_image_metadata("/path/to/image.jpg")
            >>> print(f"Image: {metadata['filename']}")
            Image: image.jpg
            >>> print(f"Size: {metadata['dimensions']} ({metadata['megapixels']} MP)")
            Size: 1920x1080 (2.07 MP)

        Note:
            EXIF data extraction requires the image format to support it
            (typically JPEG). The actual EXIF values are not included in
            the returned dictionary - only whether EXIF data exists.
        """
        try:
            # Convert to Path object for easier attribute access
            path = Path(image_path)

            # Get file system information (size, timestamps)
            file_stat = path.stat()
            file_size_kb = file_stat.st_size / 1024  # Convert bytes to KB

            # Open image with PIL to get image-specific information
            with Image.open(image_path) as img:
                # Get basic image properties
                width, height = img.size
                color_mode = img.mode  # RGB, RGBA, L (grayscale), etc.
                format_type = img.format  # JPEG, PNG, etc.

                # Attempt to extract EXIF data (mainly available in JPEG files)
                # EXIF contains camera settings, GPS data, etc.
                exif_data = {}
                if hasattr(img, '_getexif') and img._getexif():
                    exif_data = img._getexif() or {}

            # Compile all metadata into a dictionary
            metadata = {
                # File identification
                'filename': path.name,
                'file_extension': path.suffix.lower(),
                'full_path': str(path.absolute()),

                # File size
                'file_size_kb': round(file_size_kb, 2),

                # Image dimensions
                'width': width,
                'height': height,
                'dimensions': f"{width}x{height}",

                # Image properties
                'color_mode': color_mode,
                'format': format_type or path.suffix[1:].upper(),

                # Calculated values
                'megapixels': round((width * height) / 1_000_000, 2),
                'aspect_ratio': round(width / height, 2) if height > 0 else 0,

                # Timestamps (converted to human-readable format)
                'created_date': datetime.fromtimestamp(file_stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S'),
                'modified_date': datetime.fromtimestamp(file_stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),

                # EXIF presence indicator
                'has_exif': bool(exif_data),
            }

            return metadata

        except Exception as e:
            # Return partial metadata with error information
            # This allows processing to continue even if one image fails
            return {
                'filename': Path(image_path).name,
                'error': str(e),
                'file_extension': Path(image_path).suffix.lower(),
                'file_size_kb': 0,
                'width': 0,
                'height': 0,
                'dimensions': 'Unknown',
                'color_mode': 'Unknown',
                'format': 'Unknown',
                'megapixels': 0,
                'aspect_ratio': 0,
                'created_date': 'Unknown',
                'modified_date': 'Unknown',
                'has_exif': False,
                'full_path': str(Path(image_path).absolute())
            }

    def validate_image(self, image_path: str) -> tuple[bool, Optional[str]]:
        """
        Validates an image file for processing compatibility.

        This method performs comprehensive validation checks on an image file:
        1. Verifies the file exists
        2. Checks file size against the configured limit
        3. Validates the file is a readable image using PIL
        4. Confirms the format is in the supported list

        Args:
            image_path: Path to the image file to validate.

        Returns:
            tuple[bool, Optional[str]]: A tuple containing:
                - bool: True if the image is valid, False otherwise
                - Optional[str]: Error message if invalid, None if valid

        Example:
            >>> processor = ImageProcessor()
            >>> is_valid, error = processor.validate_image("photo.jpg")
            >>> if is_valid:
            ...     print("Image is ready for processing")
            ... else:
            ...     print(f"Validation failed: {error}")
            Image is ready for processing

            >>> is_valid, error = processor.validate_image("corrupt.jpg")
            >>> print(error)
            Image validation error: cannot identify image file 'corrupt.jpg'

        Validation Steps:
            1. File existence check
            2. File size check (max_size_mb)
            3. PIL verification (detects corrupt images)
            4. Format check (supported_formats)
        """
        try:
            # Step 1: Check if file exists
            if not Path(image_path).exists():
                return False, "File not found"

            # Step 2: Check file size against limit
            file_size_mb = Path(image_path).stat().st_size / (1024 * 1024)
            if file_size_mb > self.max_size_mb:
                return False, f"File too large ({file_size_mb:.2f} MB > {self.max_size_mb} MB)"

            # Step 3: Verify the file is a valid image using PIL
            # verify() performs a quick check without fully loading the image
            with Image.open(image_path) as img:
                img.verify()

            # Step 4: Check if format is in supported list
            if Path(image_path).suffix.lower() not in self.supported_formats:
                return False, f"Unsupported format: {Path(image_path).suffix}"

            # All validation checks passed
            return True, None

        except Exception as e:
            # Catch any PIL errors or unexpected issues
            return False, f"Image validation error: {str(e)}"

    def resize_if_needed(self, image_path: str, output_path: Optional[str] = None) -> str:
        """
        Resizes an image if it exceeds the maximum dimension limit.

        This method checks if an image's width or height exceeds max_dimension.
        If so, it resizes the image proportionally to fit within the limit
        while maintaining the original aspect ratio.

        The LANCZOS resampling algorithm is used for high-quality downscaling.

        Args:
            image_path: Path to the original image file.
            output_path: Path where resized image should be saved.
                        If None, the original file is overwritten.

        Returns:
            str: Path to the image (resized path or original if no resize needed).

        Example:
            >>> processor = ImageProcessor(max_dimension=1024)
            >>> # Resize and save to new location
            >>> resized = processor.resize_if_needed("large.jpg", "resized.jpg")
            Image resized: 4000x3000 -> 1024x768
            >>> print(resized)
            resized.jpg

            >>> # Resize in place (overwrites original)
            >>> resized = processor.resize_if_needed("large.jpg")
            Image resized: 4000x3000 -> 1024x768
            >>> print(resized)
            large.jpg

        Note:
            - If resize_large is False (set in constructor), this method
              returns the original path without any processing.
            - Resized images are saved with 95% quality to minimize artifacts.
            - Resize errors are caught and logged, returning the original path.
        """
        # Skip resizing if disabled in configuration
        if not self.resize_large:
            return image_path

        try:
            # Open the image to check its dimensions
            with Image.open(image_path) as img:
                width, height = img.size

                # Check if resizing is necessary
                # Image is fine if both dimensions are within the limit
                if width <= self.max_dimension and height <= self.max_dimension:
                    return image_path

                # Calculate the scaling ratio
                # Use the dimension that requires more reduction
                ratio = min(self.max_dimension / width, self.max_dimension / height)

                # Calculate new dimensions maintaining aspect ratio
                new_size = (int(width * ratio), int(height * ratio))

                # Perform the resize using high-quality LANCZOS algorithm
                # LANCZOS (also known as Lanczos3) provides excellent downscaling quality
                resized_img = img.resize(new_size, Image.Resampling.LANCZOS)

                # Determine save path (output_path or original)
                save_path = output_path or image_path

                # Save with high quality to preserve detail
                resized_img.save(save_path, quality=95)

                # Log the resize operation
                print(f"  Image resized: {width}x{height} -> {new_size[0]}x{new_size[1]}")

                return save_path

        except Exception as e:
            # Log error but don't fail - return original path
            print(f"  Resize error: {e}")
            return image_path

    def create_thumbnail(
        self,
        image_path: str,
        output_path: str,
        size: tuple[int, int] = (200, 200)
    ) -> Optional[str]:
        """
        Creates a thumbnail preview of an image.

        This method generates a small preview image (thumbnail) that can be
        used for quick visual reference without loading the full image.
        The thumbnail maintains the original aspect ratio, fitting within
        the specified size while not exceeding either dimension.

        Args:
            image_path: Path to the source image.
            output_path: Path where thumbnail should be saved.
            size: Maximum (width, height) for the thumbnail. Default: (200, 200).
                 The actual thumbnail may be smaller to maintain aspect ratio.

        Returns:
            Optional[str]: Path to the created thumbnail, or None if creation failed.

        Example:
            >>> processor = ImageProcessor()
            >>> thumb = processor.create_thumbnail(
            ...     "large_image.jpg",
            ...     "thumbnails/large_image_thumb.jpg",
            ...     size=(150, 150)
            ... )
            >>> if thumb:
            ...     print(f"Thumbnail created: {thumb}")
            Thumbnail created: thumbnails/large_image_thumb.jpg

        Note:
            - PIL's thumbnail() method modifies the image in-place internally
            - Thumbnails are saved at 85% quality for smaller file sizes
            - The LANCZOS resampling provides high-quality scaling
        """
        try:
            # Open the source image
            with Image.open(image_path) as img:
                # thumbnail() modifies img in-place, fitting within size
                # The resulting image will have the same aspect ratio as the original
                img.thumbnail(size, Image.Resampling.LANCZOS)

                # Save thumbnail with moderate quality (smaller file size)
                img.save(output_path, quality=85)

                return output_path

        except Exception as e:
            # Log error and return None to indicate failure
            print(f"  Thumbnail creation error: {e}")
            return None

    def get_batch_info(self, image_paths: List[str]) -> Dict[str, Any]:
        """
        Provides aggregate information about a collection of images.

        This method analyzes multiple images and returns summary statistics
        including total count, combined size, format distribution, and
        average resolution. Useful for reporting and progress estimation.

        Args:
            image_paths: List of paths to image files to analyze.

        Returns:
            Dict[str, Any]: Summary information containing:
                - total_count (int): Number of images in the batch
                - total_size_mb (float): Combined size of all images in MB
                - formats (Dict[str, int]): Count of each format type
                - average_resolution (str): Average dimensions as "WxH"
                - average_megapixels (float): Average megapixels per image

        Example:
            >>> processor = ImageProcessor()
            >>> images = processor.find_images("/photos")
            >>> info = processor.get_batch_info(images)
            >>> print(f"Processing {info['total_count']} images")
            Processing 50 images
            >>> print(f"Total size: {info['total_size_mb']} MB")
            Total size: 125.50 MB
            >>> print(f"Formats: {info['formats']}")
            Formats: {'JPEG': 35, 'PNG': 15}

        Note:
            - If image_paths is empty, returns a dictionary with zero values
            - Average calculations exclude any images that failed metadata extraction
            - This method may be slow for very large batches as it reads each image
        """
        # Handle empty input
        if not image_paths:
            return {
                'total_count': 0,
                'total_size_mb': 0,
                'formats': {},
                'average_resolution': 'N/A'
            }

        # Accumulators for statistics
        total_size = 0  # In KB, converted to MB at the end
        formats = {}    # Format name -> count
        resolutions = []  # List of (width, height) tuples

        # Process each image
        for img_path in image_paths:
            # Get metadata for this image
            metadata = self.get_image_metadata(img_path)

            # Accumulate file size (in KB)
            total_size += metadata.get('file_size_kb', 0)

            # Count formats
            fmt = metadata.get('format', 'Unknown')
            formats[fmt] = formats.get(fmt, 0) + 1

            # Collect resolution data (only for valid images)
            if metadata.get('width', 0) > 0:
                resolutions.append((metadata['width'], metadata['height']))

        # Calculate averages
        # Average width and height across all valid images
        avg_width = sum(r[0] for r in resolutions) / len(resolutions) if resolutions else 0
        avg_height = sum(r[1] for r in resolutions) / len(resolutions) if resolutions else 0

        # Compile and return summary statistics
        return {
            # Basic counts
            'total_count': len(image_paths),

            # Total size converted from KB to MB
            'total_size_mb': round(total_size / 1024, 2),

            # Format distribution
            'formats': formats,

            # Resolution averages
            'average_resolution': f"{int(avg_width)}x{int(avg_height)}" if resolutions else 'N/A',
            'average_megapixels': round((avg_width * avg_height) / 1_000_000, 2) if resolutions else 0
        }
