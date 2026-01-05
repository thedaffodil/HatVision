"""
Excel Generator Module

This module provides functionality for generating formatted Excel reports
from Arabic calligraphy analysis results. It creates professional-looking
spreadsheets with proper styling, formatting, and data organization.

Features:
- Professional header styling with colors
- Automatic column width adjustment
- Frozen header row for easy scrolling
- Auto-filtering for data exploration
- Alternating row colors for readability
- Conditional formatting for boolean values
- Summary statistics sheet generation

Author: HatVision Project
Version: 1.0.0
"""

from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional, Set, Tuple
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


class ExcelGenerator:
    """
    Class for generating formatted Excel reports from analysis data.

    This class creates professional Excel spreadsheets with proper styling,
    formatting, and organization for Arabic calligraphy analysis results.

    Attributes:
        COLORS (dict): Color definitions for various cell styles
        auto_adjust_columns (bool): Whether to auto-adjust column widths
        freeze_header (bool): Whether to freeze the header row

    Example:
        >>> generator = ExcelGenerator()
        >>> path = generator.create_report(data, "output.xlsx")
        >>> print(f"Report saved to: {path}")
    """

    # Color definitions for Excel styling
    # These hex codes are used for cell backgrounds and text colors
    COLORS = {
        'header_bg': 'C7E6FF',     # Light blue - header background
        'header_text': '000000',   # Black - header text
        'yes_bg': 'D4EDDA',        # Light green - "Yes" values
        'no_bg': 'F8D7DA',         # Light red - "No" values
        'alt_row': 'F8F9FA',       # Light gray - alternating rows
    }

    def __init__(self, auto_adjust_columns: bool = True, freeze_header: bool = True):
        """
        Initialize the Excel generator with formatting options.

        Args:
            auto_adjust_columns: If True, column widths will be adjusted
                                based on content. Defaults to True.
            freeze_header: If True, the header row will be frozen for
                          easier scrolling. Defaults to True.
        """
        self.auto_adjust_columns = auto_adjust_columns
        self.freeze_header = freeze_header

    def create_report(
        self,
        data: List[Dict[str, Any]],
        output_path: str,
        sheet_name: str = "Analysis Results"
    ) -> str:
        """
        Create an Excel report from analysis results.

        This method takes a list of analysis result dictionaries and creates
        a formatted Excel spreadsheet with all the data properly organized
        and styled.

        Args:
            data: List of dictionaries containing analysis results.
                  Each dictionary should contain keys like 'filename',
                  'arabic_text', 'is_quran_verse', etc.
            output_path: Path where the Excel file will be saved.
                        Parent directories will be created if needed.
            sheet_name: Name for the main data sheet. Defaults to
                       "Analysis Results".

        Returns:
            str: Absolute path of the created Excel file.

        Raises:
            ValueError: If the data list is empty.

        Example:
            >>> data = [{'filename': 'img1.jpg', 'arabic_text': '...'}]
            >>> path = generator.create_report(data, 'report.xlsx')
        """
        # Validate input data
        if not data:
            raise ValueError("Data list cannot be empty")

        # Create a new workbook and get the active worksheet
        wb = Workbook()
        ws = wb.active
        ws.title = sheet_name

        # Define column headers for the report
        # These correspond to the 27 columns in the analysis output
        headers = [
            "File Name",                              # Column 1: Original image filename
            "Arabic Text",                            # Column 2: Extracted Arabic text (RTL)
            "Latinized Transcription (Pronunciation)", # Column 3: Latin alphabet transliteration
            "Turkish Translation",                    # Column 4: Turkish translation (OUTPUT FIELD)
            "English Translation",                    # Column 5: English translation
            "Is Quranic Verse?",                      # Column 6: Boolean - is it from Quran
            "Surah Name (Turkish)",                   # Column 7: Surah name in Turkish (OUTPUT FIELD)
            "Surah Name (English)",                   # Column 8: Surah name in English
            "Verse Number",                           # Column 9: Verse number or range
            "Identification Reasoning (Turkish)",     # Column 10: Reasoning in Turkish (OUTPUT FIELD)
            "Identification Reasoning (English)",     # Column 11: Reasoning in English
            "Confidence Level",                       # Column 12: Confidence score (0.00-1.00)
            "Calligraphy Complexity Level",           # Column 13: Complexity level (1-5)
            "Complexity Level Reasoning",             # Column 14: Explanation of complexity rating
            "Image Format",                           # Column 15: Image format (JPEG, PNG, etc.)
            "Image Resolution",                       # Column 16: Image dimensions (WxH)
            "File Size (KB)",                         # Column 17: File size in kilobytes
            "Color Mode",                             # Column 18: Color mode (RGB, RGBA, etc.)
            "Megapixels",                             # Column 19: Image megapixels
            "Aspect Ratio",                           # Column 20: Width/Height ratio
            "Technical Notes (Turkish)",              # Column 21: Technical notes in Turkish (OUTPUT FIELD)
            "Technical Notes (English)",              # Column 22: Technical notes in English
            "Processing Date",                        # Column 23: Date/time of processing
            # Performance metrics for benchmark analysis
            "Processing Time (s)",                    # Column 24: API response time in seconds
            "Prompt Tokens",                          # Column 25: Input tokens used
            "Completion Tokens",                      # Column 26: Output tokens generated
            "Total Tokens"                            # Column 27: Total tokens (prompt + completion)
        ]

        # Write header row with formatting
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num)
            cell.value = header

            # Apply header styling
            cell.font = Font(bold=True, color=self.COLORS['header_text'], size=11)
            cell.fill = PatternFill(
                start_color=self.COLORS['header_bg'],
                end_color=self.COLORS['header_bg'],
                fill_type='solid'
            )
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            cell.border = self._create_border()

        # Write data rows
        for row_num, item in enumerate(data, 2):
            # Determine background color for alternating rows
            # Even rows get light gray, odd rows stay white
            row_bg = self.COLORS['alt_row'] if row_num % 2 == 0 else 'FFFFFF'

            # Column 1: File Name
            cell = ws.cell(row=row_num, column=1)
            cell.value = item.get('filename', '')
            cell.alignment = Alignment(vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 2: Arabic Text (right-aligned for RTL text)
            cell = ws.cell(row=row_num, column=2)
            cell.value = item.get('arabic_text', '')
            cell.alignment = Alignment(horizontal='right', vertical='center', wrap_text=True)
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 3: Latinized Transcription
            cell = ws.cell(row=row_num, column=3)
            cell.value = item.get('latinized_transcription', '')
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 4: Turkish Translation (OUTPUT FIELD - kept in Turkish)
            cell = ws.cell(row=row_num, column=4)
            cell.value = item.get('turkish_translation', '')
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 5: English Translation
            cell = ws.cell(row=row_num, column=5)
            cell.value = item.get('english_translation', '')
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 6: Is Quranic Verse? (with conditional coloring)
            is_verse = item.get('is_quran_verse', False)
            cell = ws.cell(row=row_num, column=6)
            cell.value = "Yes" if is_verse else "No"
            cell.alignment = Alignment(horizontal='center', vertical='center')
            # Green for Yes, Red for No
            cell_bg = self.COLORS['yes_bg'] if is_verse else self.COLORS['no_bg']
            cell.fill = PatternFill(start_color=cell_bg, end_color=cell_bg, fill_type='solid')
            cell.font = Font(bold=True)
            cell.border = self._create_border()

            # Column 7: Surah Name (Turkish) - OUTPUT FIELD
            cell = ws.cell(row=row_num, column=7)
            cell.value = item.get('surah_name_turkish', '') or ''
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 8: Surah Name (English)
            cell = ws.cell(row=row_num, column=8)
            cell.value = item.get('surah_name_english', '') or ''
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 9: Verse Number
            cell = ws.cell(row=row_num, column=9)
            cell.value = str(item.get('verse_number', '')) if item.get('verse_number') else ''
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 10: Identification Reasoning (Turkish) - OUTPUT FIELD
            cell = ws.cell(row=row_num, column=10)
            cell.value = item.get('reasoning_turkish', '')
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 11: Identification Reasoning (English)
            cell = ws.cell(row=row_num, column=11)
            cell.value = item.get('reasoning_english', '')
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 12: Confidence Level (numerical: 0.00 - 1.00)
            cell = ws.cell(row=row_num, column=12)
            confidence = item.get('confidence', 0.0)
            # Handle both numerical and legacy string formats
            if isinstance(confidence, (int, float)):
                cell.value = float(confidence)
                cell.number_format = '0.00'
            else:
                # Backward compatibility: convert legacy string values to numbers
                legacy_map = {'high': 0.90, 'medium': 0.60, 'low': 0.30}
                cell.value = legacy_map.get(str(confidence).lower(), 0.0)
                cell.number_format = '0.00'
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 13: Calligraphy Complexity Level (1-5 scale)
            cell = ws.cell(row=row_num, column=13)
            complexity = item.get('calligraphy_complexity', 3)
            # Handle both numerical and legacy string formats
            if isinstance(complexity, (int, float)):
                cell.value = int(complexity)
            else:
                # Backward compatibility: convert legacy string values to numbers
                legacy_map = {'simple': 1, 'moderate': 3, 'complex': 4, 'very_complex': 5}
                cell.value = legacy_map.get(str(complexity).lower(), 3)
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 14: Complexity Level Reasoning
            cell = ws.cell(row=row_num, column=14)
            cell.value = item.get('complexity_reasoning', '')
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 15: Image Format
            cell = ws.cell(row=row_num, column=15)
            cell.value = item.get('format', '')
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 16: Image Resolution
            cell = ws.cell(row=row_num, column=16)
            cell.value = item.get('dimensions', '')
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 17: File Size (KB)
            cell = ws.cell(row=row_num, column=17)
            cell.value = item.get('file_size_kb', 0)
            cell.number_format = '#,##0.00'
            cell.alignment = Alignment(horizontal='right', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 18: Color Mode
            cell = ws.cell(row=row_num, column=18)
            cell.value = item.get('color_mode', '')
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 19: Megapixels
            cell = ws.cell(row=row_num, column=19)
            cell.value = item.get('megapixels', 0)
            cell.number_format = '0.00'
            cell.alignment = Alignment(horizontal='right', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 20: Aspect Ratio
            cell = ws.cell(row=row_num, column=20)
            cell.value = item.get('aspect_ratio', 0)
            cell.number_format = '0.00'
            cell.alignment = Alignment(horizontal='right', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 21: Technical Notes (Turkish) - OUTPUT FIELD
            cell = ws.cell(row=row_num, column=21)
            cell.value = item.get('technical_notes_turkish', '')
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 22: Technical Notes (English)
            cell = ws.cell(row=row_num, column=22)
            cell.value = item.get('technical_notes_english', '')
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 23: Processing Date
            cell = ws.cell(row=row_num, column=23)
            cell.value = item.get('processed_date', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 24: Processing Time (seconds)
            cell = ws.cell(row=row_num, column=24)
            cell.value = item.get('processing_time_seconds', 0)
            cell.number_format = '0.00'
            cell.alignment = Alignment(horizontal='right', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 25: Prompt Tokens
            cell = ws.cell(row=row_num, column=25)
            cell.value = item.get('prompt_tokens', 0)
            cell.number_format = '#,##0'
            cell.alignment = Alignment(horizontal='right', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 26: Completion Tokens
            cell = ws.cell(row=row_num, column=26)
            cell.value = item.get('completion_tokens', 0)
            cell.number_format = '#,##0'
            cell.alignment = Alignment(horizontal='right', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 27: Total Tokens
            cell = ws.cell(row=row_num, column=27)
            cell.value = item.get('total_tokens', 0)
            cell.number_format = '#,##0'
            cell.alignment = Alignment(horizontal='right', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

        # Apply column width adjustments
        if self.auto_adjust_columns:
            self._adjust_column_widths(ws, headers)

        # Freeze the header row for easier navigation
        if self.freeze_header:
            ws.freeze_panes = 'A2'

        # Enable auto-filter for all columns
        ws.auto_filter.ref = ws.dimensions

        # Set row heights
        ws.row_dimensions[1].height = 30  # Header row - taller for wrapped text
        for row_num in range(2, len(data) + 2):
            ws.row_dimensions[row_num].height = 60  # Data rows - accommodate multi-line text

        # Add reference sheets for confidence and complexity scoring
        self.add_confidence_reference_sheet(wb)
        self.add_complexity_reference_sheet(wb)

        # Ensure output directory exists and save the file
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        wb.save(str(output_path))

        return str(output_path)

    def _create_border(self, style: str = 'thin') -> Border:
        """
        Create a cell border with the specified style.

        Args:
            style: Border style ('thin', 'medium', 'thick', etc.)
                  Defaults to 'thin'.

        Returns:
            Border: OpenPyXL Border object with all sides set.
        """
        side = Side(style=style, color='CCCCCC')
        return Border(left=side, right=side, top=side, bottom=side)

    def _adjust_column_widths(self, ws, headers: List[str]):
        """
        Adjust column widths based on predefined optimal widths.

        These widths have been tuned for readability with typical
        Arabic calligraphy analysis data.

        Args:
            ws: The worksheet to adjust.
            headers: List of header strings (used for reference).
        """
        # Predefined optimal widths for each column (in characters)
        # These are tuned based on typical content in each column
        column_widths = {
            1: 25,   # File Name - medium width for filenames
            2: 40,   # Arabic Text - wider for RTL text
            3: 35,   # Latinized Transcription - medium-wide
            4: 35,   # Turkish Translation - medium-wide
            5: 35,   # English Translation - medium-wide
            6: 15,   # Is Quranic Verse? - narrow for Yes/No
            7: 18,   # Surah Name (Turkish) - medium
            8: 18,   # Surah Name (English) - medium
            9: 12,   # Verse Number - narrow
            10: 45,  # Reasoning (Turkish) - wide for explanations
            11: 45,  # Reasoning (English) - wide for explanations
            12: 15,  # Confidence Level - narrow for numbers
            13: 22,  # Complexity Level - medium
            14: 40,  # Complexity Reasoning - wide
            15: 12,  # Image Format - narrow
            16: 15,  # Image Resolution - medium
            17: 12,  # File Size - narrow
            18: 12,  # Color Mode - narrow
            19: 12,  # Megapixels - narrow
            20: 12,  # Aspect Ratio - narrow
            21: 35,  # Technical Notes (Turkish) - medium-wide
            22: 35,  # Technical Notes (English) - medium-wide
            23: 18,  # Processing Date - medium
        }

        # Apply the widths to each column
        for col_num, width in column_widths.items():
            col_letter = get_column_letter(col_num)
            ws.column_dimensions[col_letter].width = width

    def add_summary_sheet(
        self,
        wb: Workbook,
        data: List[Dict[str, Any]],
        sheet_name: str = "Summary"
    ) -> Workbook:
        """
        Add a summary statistics sheet to an existing workbook.

        Creates a new sheet with aggregate statistics about the
        analysis results, including counts, percentages, and
        format distribution.

        Args:
            wb: The workbook to add the sheet to.
            data: List of analysis result dictionaries.
            sheet_name: Name for the summary sheet.
                       Defaults to "Summary".

        Returns:
            Workbook: The updated workbook with the summary sheet.
        """
        # Create the summary sheet at the beginning of the workbook
        ws = wb.create_sheet(sheet_name, 0)

        # Add title
        ws['A1'] = 'Arabic Calligraphy Analysis Summary'
        ws['A1'].font = Font(bold=True, size=16)
        ws['A1'].alignment = Alignment(horizontal='center')
        ws.merge_cells('A1:B1')

        # Calculate and display statistics
        stats = self._calculate_statistics(data)

        row = 3
        for key, value in stats.items():
            ws.cell(row=row, column=1).value = key
            ws.cell(row=row, column=1).font = Font(bold=True)
            ws.cell(row=row, column=2).value = value
            row += 1

        # Set column widths
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 20

        return wb

    def _calculate_statistics(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calculate summary statistics from analysis data.

        Computes various aggregate metrics including counts,
        percentages, and distributions.

        Args:
            data: List of analysis result dictionaries.

        Returns:
            dict: Dictionary containing computed statistics.
        """
        total = len(data)

        # Count Quran verses
        quran_verses = sum(1 for d in data if d.get('is_quran_verse'))

        # Calculate format distribution
        formats = {}
        for d in data:
            fmt = d.get('format', 'Unknown')
            formats[fmt] = formats.get(fmt, 0) + 1

        # Calculate confidence level distribution
        # Note: This uses legacy string format for backward compatibility
        confidence_levels = {'high': 0, 'medium': 0, 'low': 0}
        for d in data:
            conf = d.get('confidence', 'low')
            if conf in confidence_levels:
                confidence_levels[conf] += 1

        return {
            'Total Images': total,
            'Quran Verses Detected': quran_verses,
            'Non-Quran Verses': total - quran_verses,
            'Quran Verse Ratio (%)': round((quran_verses / total * 100) if total > 0 else 0, 2),
            'High Confidence': confidence_levels['high'],
            'Medium Confidence': confidence_levels['medium'],
            'Low Confidence': confidence_levels['low'],
            'Most Common Format': max(formats.items(), key=lambda x: x[1])[0] if formats else 'None',
        }

    def add_confidence_reference_sheet(self, wb: Workbook) -> Workbook:
        """
        Add a Confidence Score Reference sheet to the workbook.

        This sheet explains how the confidence score (0.00-1.00) is calculated
        based on four evaluation criteria: text readability, Quran verse matching,
        surah/verse identification, and image quality.

        Args:
            wb: The workbook to add the sheet to.

        Returns:
            Workbook: The updated workbook with the reference sheet.
        """
        ws = wb.create_sheet("Confidence Reference")

        # Define styles
        title_font = Font(bold=True, size=14, color='FFFFFF')
        title_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
        header_font = Font(bold=True, size=11)
        header_fill = PatternFill(start_color='D6DCE5', end_color='D6DCE5', fill_type='solid')
        center_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
        left_align = Alignment(horizontal='left', vertical='center', wrap_text=True)

        # Title
        ws.merge_cells('A1:D1')
        ws['A1'] = 'CONFIDENCE SCORE CALCULATION REFERENCE'
        ws['A1'].font = title_font
        ws['A1'].fill = title_fill
        ws['A1'].alignment = center_align

        # Scoring Criteria Table
        ws.merge_cells('A3:D3')
        ws['A3'] = 'Scoring Criteria (Total: 0.00 - 1.00)'
        ws['A3'].font = Font(bold=True, size=12)
        ws['A3'].fill = PatternFill(start_color='E2EFDA', end_color='E2EFDA', fill_type='solid')

        # Headers for criteria table
        criteria_headers = ['Category', 'Criteria', 'Score Range', 'Description']
        for col, header in enumerate(criteria_headers, 1):
            cell = ws.cell(row=4, column=col)
            cell.value = header
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = center_align
            cell.border = self._create_border()

        # Criteria data
        criteria_data = [
            # Text Readability (0-0.25)
            ('Text Readability', 'Completely clear and readable', '+0.25', 'Text is perfectly legible with all details visible'),
            ('Text Readability', 'Mostly readable', '+0.15-0.20', 'Text is largely readable with minor difficulties'),
            ('Text Readability', 'Partially readable', '+0.05-0.10', 'Some portions of text are difficult to read'),
            ('Text Readability', 'Difficult to read', '+0.00-0.05', 'Text is mostly illegible'),
            # Quran Verse Matching (0-0.35)
            ('Quran Verse Matching', 'Exact match', '+0.35', 'Text exactly matches a known Quran verse'),
            ('Quran Verse Matching', 'Mostly matches', '+0.20-0.30', 'Text matches with minor differences'),
            ('Quran Verse Matching', 'Partially matches', '+0.10-0.15', 'Some similarity to a verse detected'),
            ('Quran Verse Matching', 'No match / Uncertain', '+0.00', 'No verse match found'),
            # Surah/Verse ID (0-0.25)
            ('Surah/Verse ID', 'Definitely identified', '+0.25', 'Surah and verse number are certain'),
            ('Surah/Verse ID', 'Surah identified only', '+0.15', 'Surah known but verse uncertain'),
            ('Surah/Verse ID', 'Possibly identified', '+0.05-0.10', 'Possible match but not confirmed'),
            ('Surah/Verse ID', 'Could not identify', '+0.00', 'Unable to identify source'),
            # Image Quality (0-0.15)
            ('Image Quality', 'High resolution', '+0.15', 'Clear, high-quality image'),
            ('Image Quality', 'Medium quality', '+0.08-0.12', 'Acceptable image quality'),
            ('Image Quality', 'Low quality / Blurry', '+0.00-0.05', 'Poor image quality'),
        ]

        # Write criteria data with alternating colors
        for i, (category, criteria, score, desc) in enumerate(criteria_data, 5):
            row_bg = 'F8F9FA' if i % 2 == 0 else 'FFFFFF'
            for col, value in enumerate([category, criteria, score, desc], 1):
                cell = ws.cell(row=i, column=col)
                cell.value = value
                cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
                cell.alignment = left_align if col == 4 else center_align
                cell.border = self._create_border()

        # Score Interpretation Table
        interp_start_row = len(criteria_data) + 7
        ws.merge_cells(f'A{interp_start_row}:D{interp_start_row}')
        ws.cell(row=interp_start_row, column=1).value = 'Score Interpretation'
        ws.cell(row=interp_start_row, column=1).font = Font(bold=True, size=12)
        ws.cell(row=interp_start_row, column=1).fill = PatternFill(start_color='FFF2CC', end_color='FFF2CC', fill_type='solid')

        # Headers for interpretation table
        interp_headers = ['Total Score', 'Level', 'Description', '']
        for col, header in enumerate(interp_headers, 1):
            cell = ws.cell(row=interp_start_row + 1, column=col)
            cell.value = header
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = center_align
            cell.border = self._create_border()

        # Interpretation data
        interp_data = [
            ('0.95 - 1.00', 'Perfect', 'Text completely readable, exact verse match, surah/verse certain'),
            ('0.80 - 0.94', 'High', 'Text clear, strong match, minor uncertainties possible'),
            ('0.60 - 0.79', 'Medium', 'Text readable but some uncertainties exist'),
            ('0.40 - 0.59', 'Low-Medium', 'Partial reading, weak match'),
            ('0.20 - 0.39', 'Low', 'Text difficult to read, uncertain match'),
            ('0.00 - 0.19', 'Very Low', 'Text unreadable or no match at all'),
        ]

        # Color codes for interpretation levels
        level_colors = {
            'Perfect': 'C6EFCE',      # Green
            'High': 'D6EAF8',         # Light blue
            'Medium': 'FFF2CC',       # Yellow
            'Low-Medium': 'FCE4D6',   # Light orange
            'Low': 'F8CBAD',          # Orange
            'Very Low': 'F4CCCC',     # Red
        }

        for i, (score, level, desc) in enumerate(interp_data, interp_start_row + 2):
            row_color = level_colors.get(level, 'FFFFFF')
            for col, value in enumerate([score, level, desc], 1):
                cell = ws.cell(row=i, column=col)
                cell.value = value
                cell.fill = PatternFill(start_color=row_color, end_color=row_color, fill_type='solid')
                cell.alignment = center_align if col < 3 else left_align
                cell.border = self._create_border()
            # Merge description across columns 3-4
            ws.merge_cells(f'C{i}:D{i}')

        # Set column widths
        ws.column_dimensions['A'].width = 22
        ws.column_dimensions['B'].width = 28
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 55

        # Set row heights
        ws.row_dimensions[1].height = 25

        return wb

    def add_complexity_reference_sheet(self, wb: Workbook) -> Workbook:
        """
        Add a Complexity Level Reference sheet to the workbook.

        This sheet explains how the calligraphy complexity level (1-5) is
        evaluated based on writing style, ornamentation, layout, readability,
        and textual integrity.

        Args:
            wb: The workbook to add the sheet to.

        Returns:
            Workbook: The updated workbook with the reference sheet.
        """
        ws = wb.create_sheet("Complexity Reference")

        # Define styles
        title_font = Font(bold=True, size=14, color='FFFFFF')
        title_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
        header_font = Font(bold=True, size=11)
        header_fill = PatternFill(start_color='D6DCE5', end_color='D6DCE5', fill_type='solid')
        center_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
        left_align = Alignment(horizontal='left', vertical='center', wrap_text=True)

        # Title
        ws.merge_cells('A1:F1')
        ws['A1'] = 'CALLIGRAPHY COMPLEXITY LEVEL REFERENCE'
        ws['A1'].font = title_font
        ws['A1'].fill = title_fill
        ws['A1'].alignment = center_align

        # Complexity Levels Table
        ws.merge_cells('A3:F3')
        ws['A3'] = 'Complexity Levels (1-5 Scale)'
        ws['A3'].font = Font(bold=True, size=12)
        ws['A3'].fill = PatternFill(start_color='E2EFDA', end_color='E2EFDA', fill_type='solid')

        # Headers for levels table
        level_headers = ['Level', 'Name', 'Writing Style', 'Ornamentation', 'Layout', 'Readability']
        for col, header in enumerate(level_headers, 1):
            cell = ws.cell(row=4, column=col)
            cell.value = header
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = center_align
            cell.border = self._create_border()

        # Level data
        level_data = [
            (1, 'Very Low', 'Standard, clear', 'None / Negligible', 'Straight, traditional', 'High'),
            (2, 'Low', 'Largely legible', 'Light / Minimal', 'Minor artistic touches', 'High-Medium'),
            (3, 'Medium', 'Noticeably stylized', 'Medium level', 'Controlled distortions', 'Somewhat reduced'),
            (4, 'High', 'Heavily stylized', 'Heavy decorative', 'Geometric / Unusual', 'Significantly reduced'),
            (5, 'Very High', 'Extremely stylized', 'Extremely heavy', 'Abstract / Experimental', 'Very low'),
        ]

        # Color codes for complexity levels
        level_colors = {
            1: 'C6EFCE',  # Green - easiest
            2: 'D6EAF8',  # Light blue
            3: 'FFF2CC',  # Yellow
            4: 'FCE4D6',  # Light orange
            5: 'F4CCCC',  # Red - hardest
        }

        for i, (level, name, style, orn, layout, read) in enumerate(level_data, 5):
            row_color = level_colors.get(level, 'FFFFFF')
            for col, value in enumerate([level, name, style, orn, layout, read], 1):
                cell = ws.cell(row=i, column=col)
                cell.value = value
                cell.fill = PatternFill(start_color=row_color, end_color=row_color, fill_type='solid')
                cell.alignment = center_align
                cell.border = self._create_border()

        # Additional column: Text Integrity
        ws.cell(row=4, column=7).value = 'Text Integrity'
        ws.cell(row=4, column=7).font = header_font
        ws.cell(row=4, column=7).fill = header_fill
        ws.cell(row=4, column=7).alignment = center_align
        ws.cell(row=4, column=7).border = self._create_border()

        integrity_data = ['Complete verse/text', 'Preserved', 'Partial verse/text', 'Partially compromised', 'Largely lost']
        for i, integrity in enumerate(integrity_data, 5):
            cell = ws.cell(row=i, column=7)
            cell.value = integrity
            cell.fill = PatternFill(start_color=level_colors.get(i-4, 'FFFFFF'), end_color=level_colors.get(i-4, 'FFFFFF'), fill_type='solid')
            cell.alignment = center_align
            cell.border = self._create_border()

        # Evaluation Criteria Table
        criteria_start_row = 12
        ws.merge_cells(f'A{criteria_start_row}:G{criteria_start_row}')
        ws.cell(row=criteria_start_row, column=1).value = 'Evaluation Criteria'
        ws.cell(row=criteria_start_row, column=1).font = Font(bold=True, size=12)
        ws.cell(row=criteria_start_row, column=1).fill = PatternFill(start_color='FFF2CC', end_color='FFF2CC', fill_type='solid')

        # Headers for criteria table
        criteria_headers = ['Criterion', 'Options', '', '', '', '', '']
        for col, header in enumerate(criteria_headers, 1):
            cell = ws.cell(row=criteria_start_row + 1, column=col)
            cell.value = header
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = center_align
            cell.border = self._create_border()

        # Merge Options header
        ws.merge_cells(f'B{criteria_start_row + 1}:G{criteria_start_row + 1}')

        # Criteria data
        criteria_rows = [
            ('Writing Style', 'Standard', 'Stylized', 'Heavily Stylized', '', '', ''),
            ('Ornamentation Density', 'None', 'Light', 'Medium', 'Heavy', 'Very Heavy', ''),
            ('Composition and Layout', 'Straight', 'Distorted', 'Geometric', 'Abstract', '', ''),
            ('Readability', 'High', 'Medium', 'Low', 'Very Low', '', ''),
            ('Textual Integrity', 'Complete Verse', 'Partial Verse', 'Word Group', 'Abstract Form', '', ''),
        ]

        for i, row_data in enumerate(criteria_rows, criteria_start_row + 2):
            row_bg = 'F8F9FA' if i % 2 == 0 else 'FFFFFF'
            for col, value in enumerate(row_data, 1):
                cell = ws.cell(row=i, column=col)
                cell.value = value
                cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
                cell.alignment = center_align
                cell.border = self._create_border()

        # Set column widths
        ws.column_dimensions['A'].width = 22
        ws.column_dimensions['B'].width = 18
        ws.column_dimensions['C'].width = 18
        ws.column_dimensions['D'].width = 20
        ws.column_dimensions['E'].width = 18
        ws.column_dimensions['F'].width = 18
        ws.column_dimensions['G'].width = 20

        # Set row heights
        ws.row_dimensions[1].height = 25

        return wb

    def read_existing_report(self, excel_path: str) -> Tuple[List[Dict[str, Any]], Set[str]]:
        """
        Read an existing Excel report and extract processed filenames.

        This method reads an existing analysis report and returns:
        1. All existing data rows as dictionaries
        2. A set of all processed filenames

        Args:
            excel_path: Path to the existing Excel file

        Returns:
            Tuple containing:
                - List of dictionaries with all existing data
                - Set of filenames that have been processed

        Raises:
            FileNotFoundError: If the Excel file doesn't exist
            ValueError: If the file format is invalid
        """
        excel_path = Path(excel_path)
        if not excel_path.exists():
            raise FileNotFoundError(f"Excel file not found: {excel_path}")

        wb = load_workbook(str(excel_path))
        ws = wb.active

        # Expected column mapping (1-indexed)
        column_map = {
            1: 'filename',
            2: 'arabic_text',
            3: 'latinized_transcription',
            4: 'turkish_translation',
            5: 'english_translation',
            6: 'is_quran_verse',
            7: 'surah_name_turkish',
            8: 'surah_name_english',
            9: 'verse_number',
            10: 'reasoning_turkish',
            11: 'reasoning_english',
            12: 'confidence',
            13: 'calligraphy_complexity',
            14: 'complexity_reasoning',
            15: 'format',
            16: 'dimensions',
            17: 'file_size_kb',
            18: 'color_mode',
            19: 'megapixels',
            20: 'aspect_ratio',
            21: 'technical_notes_turkish',
            22: 'technical_notes_english',
            23: 'processed_date'
        }

        data = []
        processed_filenames = set()

        # Skip header row (row 1), read data rows
        for row_num in range(2, ws.max_row + 1):
            row_data = {'_row_number': row_num}
            for col_num, field_name in column_map.items():
                cell_value = ws.cell(row=row_num, column=col_num).value

                # Convert special values
                if field_name == 'is_quran_verse':
                    cell_value = cell_value == 'Yes' if isinstance(cell_value, str) else bool(cell_value)
                elif field_name in ('confidence', 'file_size_kb', 'megapixels', 'aspect_ratio'):
                    cell_value = float(cell_value) if cell_value is not None else 0.0
                elif field_name == 'calligraphy_complexity':
                    cell_value = int(cell_value) if cell_value is not None else 3

                row_data[field_name] = cell_value

            # Track filename
            if row_data.get('filename'):
                processed_filenames.add(row_data['filename'])
                data.append(row_data)

        wb.close()
        return data, processed_filenames

    def get_error_records(self, excel_path: str) -> List[Dict[str, Any]]:
        """
        Get records that have processing errors.

        A record is considered an error if:
        - ANY column contains "error" (case-insensitive)
        - OR arabic_text is empty

        Args:
            excel_path: Path to the existing Excel file

        Returns:
            List of error records with their row numbers
        """
        data, _ = self.read_existing_report(excel_path)
        error_records = []

        for record in data:
            is_error = False

            # Check ALL columns for "error" keyword (case-insensitive)
            for key, value in record.items():
                if value and isinstance(value, str):
                    if 'error' in value.lower():
                        is_error = True
                        break

            # Check for empty arabic_text (indicates failed processing)
            if not record.get('arabic_text'):
                is_error = True

            if is_error:
                error_records.append(record)

        return error_records

    def get_incomplete_records(self, excel_path: str) -> List[Dict[str, Any]]:
        """
        Get records that have incomplete data (empty columns).

        A record is considered incomplete if ANY of the key columns is empty.
        This catches partial parse failures where some data was extracted but not all.

        Key columns checked:
        - arabic_text
        - latinized_transcription
        - turkish_translation
        - english_translation
        - reasoning_turkish
        - reasoning_english
        - confidence (must be > 0)

        Args:
            excel_path: Path to the existing Excel file

        Returns:
            List of incomplete records with their row numbers
        """
        data, _ = self.read_existing_report(excel_path)
        incomplete_records = []

        # Columns that must have values for a complete record
        required_columns = [
            'arabic_text',
            'latinized_transcription',
            'turkish_translation',
            'english_translation',
            'reasoning_turkish',
            'reasoning_english',
        ]

        for record in data:
            is_incomplete = False

            # Check required text columns
            for col in required_columns:
                value = record.get(col)
                if value is None or (isinstance(value, str) and not value.strip()):
                    is_incomplete = True
                    break

            # Check confidence (should be > 0 for successful processing)
            if record.get('confidence', 0) == 0:
                is_incomplete = True

            # Skip if it's already marked as an error (those are handled by get_error_records)
            reasoning_tr = record.get('reasoning_turkish', '') or ''
            if 'Processing error' in reasoning_tr:
                continue

            if is_incomplete:
                incomplete_records.append(record)

        return incomplete_records

    def update_record(self, excel_path: str, row_number: int, new_data: Dict[str, Any]) -> bool:
        """
        Update a specific row in the Excel file with new data.

        Args:
            excel_path: Path to the existing Excel file
            row_number: Row number to update (1-indexed, row 1 is header)
            new_data: Dictionary with new values to write

        Returns:
            bool: True if update was successful
        """
        excel_path = Path(excel_path)
        if not excel_path.exists():
            raise FileNotFoundError(f"Excel file not found: {excel_path}")

        wb = load_workbook(str(excel_path))
        ws = wb.active

        # Column mapping (field name -> column number)
        field_to_col = {
            'filename': 1,
            'arabic_text': 2,
            'latinized_transcription': 3,
            'turkish_translation': 4,
            'english_translation': 5,
            'is_quran_verse': 6,
            'surah_name_turkish': 7,
            'surah_name_english': 8,
            'verse_number': 9,
            'reasoning_turkish': 10,
            'reasoning_english': 11,
            'confidence': 12,
            'calligraphy_complexity': 13,
            'complexity_reasoning': 14,
            'format': 15,
            'dimensions': 16,
            'file_size_kb': 17,
            'color_mode': 18,
            'megapixels': 19,
            'aspect_ratio': 20,
            'technical_notes_turkish': 21,
            'technical_notes_english': 22,
            'processed_date': 23
        }

        # Determine background color for the row
        row_bg = self.COLORS['alt_row'] if row_number % 2 == 0 else 'FFFFFF'

        # Update each field
        for field_name, col_num in field_to_col.items():
            if field_name in new_data:
                cell = ws.cell(row=row_number, column=col_num)
                value = new_data[field_name]

                # Handle special formatting
                if field_name == 'is_quran_verse':
                    cell.value = "Yes" if value else "No"
                    cell_bg = self.COLORS['yes_bg'] if value else self.COLORS['no_bg']
                    cell.fill = PatternFill(start_color=cell_bg, end_color=cell_bg, fill_type='solid')
                    cell.font = Font(bold=True)
                    cell.alignment = Alignment(horizontal='center', vertical='center')
                elif field_name == 'confidence':
                    cell.value = float(value) if value is not None else 0.0
                    cell.number_format = '0.00'
                    cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
                elif field_name == 'calligraphy_complexity':
                    cell.value = int(value) if value is not None else 3
                    cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
                elif field_name == 'arabic_text':
                    cell.value = value
                    cell.alignment = Alignment(horizontal='right', vertical='center', wrap_text=True)
                    cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
                elif field_name in ('file_size_kb',):
                    cell.value = value
                    cell.number_format = '#,##0.00'
                    cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
                elif field_name in ('megapixels', 'aspect_ratio'):
                    cell.value = value
                    cell.number_format = '0.00'
                    cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
                else:
                    cell.value = value if value is not None else ''
                    cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')

                cell.border = self._create_border()

        # Save the workbook
        wb.save(str(excel_path))
        wb.close()
        return True

    def append_records(self, excel_path: str, new_records: List[Dict[str, Any]]) -> int:
        """
        Append new records to an existing Excel file.

        Args:
            excel_path: Path to the existing Excel file
            new_records: List of dictionaries with new data to append

        Returns:
            int: Number of records appended
        """
        excel_path = Path(excel_path)
        if not excel_path.exists():
            raise FileNotFoundError(f"Excel file not found: {excel_path}")

        wb = load_workbook(str(excel_path))
        ws = wb.active

        # Find the next empty row
        next_row = ws.max_row + 1

        # Append each new record
        for i, item in enumerate(new_records):
            row_num = next_row + i
            row_bg = self.COLORS['alt_row'] if row_num % 2 == 0 else 'FFFFFF'

            # Column 1: File Name
            cell = ws.cell(row=row_num, column=1)
            cell.value = item.get('filename', '')
            cell.alignment = Alignment(vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 2: Arabic Text (right-aligned for RTL text)
            cell = ws.cell(row=row_num, column=2)
            cell.value = item.get('arabic_text', '')
            cell.alignment = Alignment(horizontal='right', vertical='center', wrap_text=True)
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 3: Latinized Transcription
            cell = ws.cell(row=row_num, column=3)
            cell.value = item.get('latinized_transcription', '')
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 4: Turkish Translation
            cell = ws.cell(row=row_num, column=4)
            cell.value = item.get('turkish_translation', '')
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 5: English Translation
            cell = ws.cell(row=row_num, column=5)
            cell.value = item.get('english_translation', '')
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 6: Is Quranic Verse?
            is_verse = item.get('is_quran_verse', False)
            cell = ws.cell(row=row_num, column=6)
            cell.value = "Yes" if is_verse else "No"
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell_bg = self.COLORS['yes_bg'] if is_verse else self.COLORS['no_bg']
            cell.fill = PatternFill(start_color=cell_bg, end_color=cell_bg, fill_type='solid')
            cell.font = Font(bold=True)
            cell.border = self._create_border()

            # Column 7: Surah Name (Turkish)
            cell = ws.cell(row=row_num, column=7)
            cell.value = item.get('surah_name_turkish', '') or ''
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 8: Surah Name (English)
            cell = ws.cell(row=row_num, column=8)
            cell.value = item.get('surah_name_english', '') or ''
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 9: Verse Number
            cell = ws.cell(row=row_num, column=9)
            cell.value = str(item.get('verse_number', '')) if item.get('verse_number') else ''
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 10: Identification Reasoning (Turkish)
            cell = ws.cell(row=row_num, column=10)
            cell.value = item.get('reasoning_turkish', '')
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 11: Identification Reasoning (English)
            cell = ws.cell(row=row_num, column=11)
            cell.value = item.get('reasoning_english', '')
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 12: Confidence Level
            cell = ws.cell(row=row_num, column=12)
            confidence = item.get('confidence', 0.0)
            if isinstance(confidence, (int, float)):
                cell.value = float(confidence)
                cell.number_format = '0.00'
            else:
                legacy_map = {'high': 0.90, 'medium': 0.60, 'low': 0.30}
                cell.value = legacy_map.get(str(confidence).lower(), 0.0)
                cell.number_format = '0.00'
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 13: Calligraphy Complexity Level
            cell = ws.cell(row=row_num, column=13)
            complexity = item.get('calligraphy_complexity', 3)
            if isinstance(complexity, (int, float)):
                cell.value = int(complexity)
            else:
                legacy_map = {'simple': 1, 'moderate': 3, 'complex': 4, 'very_complex': 5}
                cell.value = legacy_map.get(str(complexity).lower(), 3)
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 14: Complexity Level Reasoning
            cell = ws.cell(row=row_num, column=14)
            cell.value = item.get('complexity_reasoning', '')
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 15: Image Format
            cell = ws.cell(row=row_num, column=15)
            cell.value = item.get('format', '')
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 16: Image Resolution
            cell = ws.cell(row=row_num, column=16)
            cell.value = item.get('dimensions', '')
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 17: File Size (KB)
            cell = ws.cell(row=row_num, column=17)
            cell.value = item.get('file_size_kb', 0)
            cell.number_format = '#,##0.00'
            cell.alignment = Alignment(horizontal='right', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 18: Color Mode
            cell = ws.cell(row=row_num, column=18)
            cell.value = item.get('color_mode', '')
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 19: Megapixels
            cell = ws.cell(row=row_num, column=19)
            cell.value = item.get('megapixels', 0)
            cell.number_format = '0.00'
            cell.alignment = Alignment(horizontal='right', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 20: Aspect Ratio
            cell = ws.cell(row=row_num, column=20)
            cell.value = item.get('aspect_ratio', 0)
            cell.number_format = '0.00'
            cell.alignment = Alignment(horizontal='right', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 21: Technical Notes (Turkish)
            cell = ws.cell(row=row_num, column=21)
            cell.value = item.get('technical_notes_turkish', '')
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 22: Technical Notes (English)
            cell = ws.cell(row=row_num, column=22)
            cell.value = item.get('technical_notes_english', '')
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Column 23: Processing Date
            cell = ws.cell(row=row_num, column=23)
            cell.value = item.get('processed_date', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color=row_bg, end_color=row_bg, fill_type='solid')
            cell.border = self._create_border()

            # Set row height
            ws.row_dimensions[row_num].height = 60

        # Update auto-filter to include new rows
        ws.auto_filter.ref = ws.dimensions

        # Save the workbook
        wb.save(str(excel_path))
        wb.close()

        return len(new_records)
