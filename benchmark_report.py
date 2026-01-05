#!/usr/bin/env python3
"""
Benchmark Report Generator Module

This module generates comprehensive HTML benchmark reports from multiple
model output Excel files. It analyzes and compares model performance
across various metrics.

Features:
- Automatic Excel file discovery by date
- Cross-model comparison and analysis
- Interactive HTML report with Chart.js visualizations
- DataTables integration for sortable tables
- Dark mode and PDF export support
- Detailed statistical analysis

Usage:
    python benchmark_report.py --files file1.xlsx file2.xlsx file3.xlsx
    python benchmark_report.py --dir data/output --count 3
    python benchmark_report.py --dir data/output --output report.html

Author: HatVision Project
Version: 1.0.0
"""

import os
import sys
import argparse
import re
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Tuple, Optional
from collections import Counter
from openpyxl import load_workbook
from colorama import Fore, Style, init

# Initialize colorama
init()


class BenchmarkAnalyzer:
    """
    Analyzes multiple Excel output files and generates comparison data.
    """

    def __init__(self, excel_files: List[str], verbose: bool = False):
        """
        Initialize the analyzer with Excel file paths.

        Args:
            excel_files: List of paths to Excel files to analyze
            verbose: Enable detailed output
        """
        self.excel_files = excel_files
        self.verbose = verbose
        self.models_data = {}
        self.model_names = []

    def _extract_model_name(self, filename: str) -> str:
        """
        Extract model name from filename.

        Args:
            filename: Excel filename

        Returns:
            Extracted model name
        """
        # Pattern: arabic_calligraphy_analysis_{model}_{timestamp}.xlsx
        match = re.search(r'arabic_calligraphy_analysis_(.+?)_\d{8}_\d{6}\.xlsx', filename)
        if match:
            return match.group(1)
        return Path(filename).stem

    def _read_excel_data(self, filepath: str) -> List[Dict[str, Any]]:
        """
        Read data from an Excel file.

        Args:
            filepath: Path to Excel file

        Returns:
            List of row dictionaries
        """
        wb = load_workbook(filepath, read_only=True, data_only=True)
        ws = wb.active

        # Get headers from first row
        headers = []
        for cell in ws[1]:
            headers.append(cell.value if cell.value else f"Column_{cell.column}")

        # Read data rows
        data = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            row_dict = {}
            for i, value in enumerate(row):
                if i < len(headers):
                    row_dict[headers[i]] = value
            if row_dict.get('File Name'):  # Skip empty rows
                data.append(row_dict)

        wb.close()
        return data

    def analyze(self) -> Dict[str, Any]:
        """
        Analyze all Excel files and generate comparison data.

        Returns:
            Dictionary containing all analysis results
        """
        if self.verbose:
            print(f"{Fore.CYAN}Analyzing {len(self.excel_files)} Excel files...{Style.RESET_ALL}")

        # Read all files
        for filepath in self.excel_files:
            filename = Path(filepath).name
            model_name = self._extract_model_name(filename)
            self.model_names.append(model_name)

            if self.verbose:
                print(f"  Reading: {filename} ({model_name})")

            data = self._read_excel_data(filepath)
            self.models_data[model_name] = {
                'filename': filename,
                'filepath': filepath,
                'data': data,
                'count': len(data)
            }

        # Generate analysis
        analysis = {
            'models': self.model_names,
            'total_images': self._get_total_images(),
            'success_rates': self._calculate_success_rates(),
            'confidence_stats': self._calculate_confidence_stats(),
            'quranic_stats': self._calculate_quranic_stats(),
            'surah_stats': self._calculate_surah_stats(),
            'text_diversity': self._calculate_text_diversity(),
            'complexity_stats': self._calculate_complexity_stats(),
            'cross_model_agreement': self._calculate_agreement(),
            'top_texts': self._get_top_texts(),
            'sample_comparisons': self._get_sample_comparisons(),
            'generation_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        if self.verbose:
            print(f"{Fore.GREEN}Analysis complete!{Style.RESET_ALL}")

        return analysis

    def _get_total_images(self) -> int:
        """Get total number of images analyzed."""
        counts = [m['count'] for m in self.models_data.values()]
        return max(counts) if counts else 0

    def _calculate_success_rates(self) -> Dict[str, Dict[str, float]]:
        """Calculate success rates for each model."""
        results = {}
        for model, info in self.models_data.items():
            data = info['data']
            total = len(data)
            successful = sum(1 for row in data if row.get('Arabic Text'))
            results[model] = {
                'total': total,
                'successful': successful,
                'failed': total - successful,
                'rate': round((successful / total * 100) if total > 0 else 0, 1)
            }
        return results

    def _calculate_confidence_stats(self) -> Dict[str, Dict[str, Any]]:
        """Calculate confidence level statistics for each model."""
        results = {}
        for model, info in self.models_data.items():
            data = info['data']
            confidences = []
            low = medium = high = 0

            for row in data:
                conf = row.get('Confidence Level', 0)
                if conf is None:
                    conf = 0
                # Handle percentage strings
                if isinstance(conf, str):
                    conf = float(conf.replace('%', '')) / 100
                confidences.append(float(conf))

                # Categorize
                if conf < 0.5:
                    low += 1
                elif conf < 0.8:
                    medium += 1
                else:
                    high += 1

            avg = sum(confidences) / len(confidences) if confidences else 0
            sorted_conf = sorted(confidences)
            median = sorted_conf[len(sorted_conf) // 2] if sorted_conf else 0

            results[model] = {
                'average': round(avg * 100, 1),
                'median': round(median * 100, 1),
                'min': round(min(confidences) * 100, 1) if confidences else 0,
                'max': round(max(confidences) * 100, 1) if confidences else 0,
                'low': low,
                'medium': medium,
                'high': high
            }
        return results

    def _calculate_quranic_stats(self) -> Dict[str, Dict[str, int]]:
        """Calculate Quranic verse detection statistics."""
        results = {}
        for model, info in self.models_data.items():
            data = info['data']
            yes_count = sum(1 for row in data
                           if str(row.get('Is Quranic Verse?', '')).lower() in ['yes', 'true', '1', 'evet'])
            no_count = len(data) - yes_count

            results[model] = {
                'yes': yes_count,
                'no': no_count,
                'rate': round((yes_count / len(data) * 100) if data else 0, 1)
            }
        return results

    def _calculate_surah_stats(self) -> Dict[str, Dict[str, int]]:
        """Calculate Surah detection statistics."""
        results = {}
        for model, info in self.models_data.items():
            data = info['data']
            surah_counts = Counter()

            for row in data:
                surah = row.get('Surah Name (English)') or row.get('Surah Name (Turkish)')
                if surah and str(surah).strip():
                    # Normalize surah name
                    surah_clean = str(surah).strip()
                    surah_counts[surah_clean] += 1

            results[model] = dict(surah_counts.most_common(20))
        return results

    def _calculate_text_diversity(self) -> Dict[str, Dict[str, Any]]:
        """Calculate text diversity metrics."""
        results = {}
        for model, info in self.models_data.items():
            data = info['data']
            texts = [str(row.get('Arabic Text', '')).strip() for row in data if row.get('Arabic Text')]
            unique_texts = set(texts)

            lengths = [len(t) for t in texts]
            avg_length = sum(lengths) / len(lengths) if lengths else 0

            results[model] = {
                'total_texts': len(texts),
                'unique_texts': len(unique_texts),
                'diversity_ratio': round(len(unique_texts) / len(texts) * 100, 1) if texts else 0,
                'avg_length': round(avg_length, 1),
                'max_length': max(lengths) if lengths else 0,
                'min_length': min(lengths) if lengths else 0
            }
        return results

    def _calculate_complexity_stats(self) -> Dict[str, Dict[str, Any]]:
        """Calculate complexity level statistics."""
        results = {}
        for model, info in self.models_data.items():
            data = info['data']
            complexity_counts = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
            complexities = []

            for row in data:
                level = row.get('Calligraphy Complexity Level', 3)
                if level is None:
                    level = 3
                level = int(level) if isinstance(level, (int, float)) else 3
                level = max(1, min(5, level))  # Clamp to 1-5
                complexity_counts[level] += 1
                complexities.append(level)

            avg = sum(complexities) / len(complexities) if complexities else 3

            results[model] = {
                'distribution': complexity_counts,
                'average': round(avg, 2),
                'percentages': {
                    k: round(v / len(data) * 100, 1) if data else 0
                    for k, v in complexity_counts.items()
                }
            }
        return results

    def _calculate_agreement(self) -> Dict[str, int]:
        """Calculate cross-model agreement statistics."""
        if len(self.models_data) < 2:
            return {'all_agree': 0, 'none_extracted': 0, 'partial': 0}

        # Build filename -> model results map
        file_results = {}
        for model, info in self.models_data.items():
            for row in info['data']:
                filename = row.get('File Name', '')
                if filename not in file_results:
                    file_results[filename] = {}
                file_results[filename][model] = bool(row.get('Arabic Text'))

        all_agree = 0
        none_extracted = 0
        partial = 0

        for filename, results in file_results.items():
            successes = sum(results.values())
            if successes == len(self.models_data):
                all_agree += 1
            elif successes == 0:
                none_extracted += 1
            else:
                partial += 1

        return {
            'all_agree': all_agree,
            'none_extracted': none_extracted,
            'partial': partial,
            'total': len(file_results)
        }

    def _get_top_texts(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get most commonly extracted texts across models."""
        text_counts = Counter()
        text_models = {}

        for model, info in self.models_data.items():
            for row in info['data']:
                text = str(row.get('Arabic Text', '')).strip()
                if text and len(text) > 5:
                    text_counts[text] += 1
                    if text not in text_models:
                        text_models[text] = set()
                    text_models[text].add(model)

        results = []
        for text, count in text_counts.most_common(limit):
            results.append({
                'text': text[:100] + '...' if len(text) > 100 else text,
                'count': count,
                'models': list(text_models[text])
            })

        return results

    def _get_sample_comparisons(self, limit: int = 5) -> Dict[str, List[Dict[str, Any]]]:
        """Get sample comparisons for different scenarios."""
        # Build filename -> all model data map
        file_data = {}
        for model, info in self.models_data.items():
            for row in info['data']:
                filename = row.get('File Name', '')
                if filename not in file_data:
                    file_data[filename] = {}
                file_data[filename][model] = row

        best_agreement = []
        only_one_success = []
        all_failed = []

        for filename, model_results in file_data.items():
            successes = {m: bool(r.get('Arabic Text')) for m, r in model_results.items()}
            success_count = sum(successes.values())

            sample = {
                'filename': filename,
                'results': {m: r.get('Arabic Text', '')[:50] if r.get('Arabic Text') else '[Failed]'
                           for m, r in model_results.items()}
            }

            if success_count == len(self.models_data) and len(best_agreement) < limit:
                best_agreement.append(sample)
            elif success_count == 1 and len(only_one_success) < limit:
                sample['successful_model'] = [m for m, s in successes.items() if s][0]
                only_one_success.append(sample)
            elif success_count == 0 and len(all_failed) < limit:
                all_failed.append(sample)

        return {
            'best_agreement': best_agreement,
            'only_one_success': only_one_success,
            'all_failed': all_failed
        }


class BenchmarkReportGenerator:
    """
    Generates HTML benchmark reports from analysis data.
    """

    def __init__(self, analysis: Dict[str, Any], output_path: str):
        """
        Initialize the report generator.

        Args:
            analysis: Analysis data from BenchmarkAnalyzer
            output_path: Path for output HTML file
        """
        self.analysis = analysis
        self.output_path = output_path
        self.models = analysis['models']

    def _get_model_color(self, index: int) -> str:
        """Get color for model by index."""
        colors = ['#4299e1', '#48bb78', '#ed8936', '#9f7aea', '#f56565']
        return colors[index % len(colors)]

    def _get_model_colors_dict(self) -> Dict[str, str]:
        """Get color mapping for all models."""
        return {model: self._get_model_color(i) for i, model in enumerate(self.models)}

    def generate(self) -> str:
        """
        Generate the HTML report.

        Returns:
            Path to generated HTML file
        """
        html = self._build_html()

        with open(self.output_path, 'w', encoding='utf-8') as f:
            f.write(html)

        return self.output_path

    def _build_html(self) -> str:
        """Build the complete HTML report."""
        colors = self._get_model_colors_dict()

        # Build sections
        html_parts = [
            self._build_head(),
            self._build_header(),
            self._build_executive_summary(),
            self._build_success_rates_section(),
            self._build_confidence_section(),
            self._build_quranic_section(),
            self._build_diversity_section(),
            self._build_complexity_section(),
            self._build_agreement_section(),
            self._build_samples_section(),
            self._build_footer(),
            self._build_scripts(colors)
        ]

        return '\n'.join(html_parts)

    def _build_head(self) -> str:
        """Build HTML head section."""
        return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>HatVision Benchmark Report</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script src="https://code.jquery.com/jquery-3.7.0.min.js"></script>
    <script src="https://cdn.datatables.net/1.13.6/js/jquery.dataTables.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/html2pdf.js/0.10.1/html2pdf.bundle.min.js"></script>
    <link rel="stylesheet" href="https://cdn.datatables.net/1.13.6/css/jquery.dataTables.min.css">
    {self._build_styles()}
</head>
<body>
    <div class="control-bar">
        <button class="control-btn" onclick="toggleDarkMode()">
            <span id="darkModeIcon">🌙</span> Dark Mode
        </button>
        <button class="control-btn" onclick="exportPDF()">
            📄 Export PDF
        </button>
    </div>
    <div class="container" id="report-content">'''

    def _build_styles(self) -> str:
        """Build CSS styles."""
        return '''<style>
        :root {
            --primary: #1a365d;
            --secondary: #2c5282;
            --accent: #ed8936;
            --success: #48bb78;
            --warning: #ecc94b;
            --danger: #f56565;
            --light: #f7fafc;
            --dark: #1a202c;
        }

        * { margin: 0; padding: 0; box-sizing: border-box; }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
            transition: all 0.3s ease;
        }

        body.dark-mode {
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 25px 50px -12px rgba(0,0,0,0.25);
            overflow: hidden;
        }

        body.dark-mode .container {
            background: #1e1e1e;
            color: #e0e0e0;
        }

        .control-bar {
            position: fixed;
            top: 20px;
            right: 20px;
            z-index: 1000;
            display: flex;
            gap: 10px;
        }

        .control-btn {
            padding: 10px 20px;
            border: none;
            border-radius: 10px;
            background: white;
            cursor: pointer;
            font-weight: 600;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            transition: all 0.3s ease;
        }

        .control-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(0,0,0,0.15);
        }

        .header {
            background: linear-gradient(135deg, var(--primary) 0%, var(--secondary) 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }

        .header h1 { font-size: 2.5rem; margin-bottom: 10px; }
        .header .subtitle { opacity: 0.9; font-size: 1.1rem; }

        .meta {
            display: flex;
            justify-content: center;
            gap: 20px;
            margin-top: 20px;
            flex-wrap: wrap;
        }

        .meta-item {
            background: rgba(255,255,255,0.2);
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 0.9rem;
        }

        .section {
            padding: 40px;
            border-bottom: 1px solid #e2e8f0;
        }

        body.dark-mode .section {
            border-bottom-color: #333;
        }

        .section-title {
            font-size: 1.5rem;
            color: var(--primary);
            margin-bottom: 25px;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        body.dark-mode .section-title {
            color: #90cdf4;
        }

        .chart-row {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 30px;
            margin-bottom: 30px;
        }

        .chart-container {
            background: #f8fafc;
            border-radius: 15px;
            padding: 20px;
        }

        body.dark-mode .chart-container {
            background: #2d2d2d;
        }

        .chart-container h3 {
            text-align: center;
            margin-bottom: 15px;
            color: var(--secondary);
        }

        body.dark-mode .chart-container h3 {
            color: #90cdf4;
        }

        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }

        .stat-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            border-radius: 15px;
            text-align: center;
        }

        .stat-card .value {
            font-size: 2.5rem;
            font-weight: bold;
        }

        .stat-card .label {
            opacity: 0.9;
            margin-top: 5px;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }

        th, td {
            padding: 12px 15px;
            text-align: left;
            border-bottom: 1px solid #e2e8f0;
        }

        body.dark-mode th, body.dark-mode td {
            border-bottom-color: #333;
        }

        th {
            background: var(--primary);
            color: white;
        }

        tr:nth-child(even) {
            background: #f8fafc;
        }

        body.dark-mode tr:nth-child(even) {
            background: #2d2d2d;
        }

        .insight-card {
            background: #f0fff4;
            border-left: 4px solid var(--success);
            padding: 20px;
            border-radius: 0 10px 10px 0;
            margin: 15px 0;
        }

        .insight-card.warning {
            background: #fffaf0;
            border-left-color: var(--warning);
        }

        .insight-card.critical {
            background: #fff5f5;
            border-left-color: var(--danger);
        }

        body.dark-mode .insight-card {
            background: #1a3a1a;
        }

        body.dark-mode .insight-card.warning {
            background: #3a3a1a;
        }

        body.dark-mode .insight-card.critical {
            background: #3a1a1a;
        }

        .progress-bar {
            height: 30px;
            background: #e2e8f0;
            border-radius: 15px;
            overflow: hidden;
            margin: 10px 0;
        }

        .progress-fill {
            height: 100%;
            border-radius: 15px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: bold;
            transition: width 0.5s ease;
        }

        .footer {
            background: var(--dark);
            color: white;
            padding: 30px;
            text-align: center;
        }

        @media (max-width: 768px) {
            .chart-row { grid-template-columns: 1fr; }
            .header h1 { font-size: 1.8rem; }
            .section { padding: 20px; }
        }

        @media print {
            .control-bar { display: none !important; }
            body { background: white !important; }
            .section { break-inside: avoid; page-break-inside: avoid; }
        }
    </style>'''

    def _build_header(self) -> str:
        """Build header section."""
        a = self.analysis
        return f'''
        <div class="header">
            <h1>HatVision Benchmark Report</h1>
            <p class="subtitle">Comprehensive Arabic Calligraphy Text Extraction Performance Analysis</p>
            <div class="meta">
                <span class="meta-item">{a['total_images']} Images</span>
                <span class="meta-item">{len(self.models)} Models</span>
                <span class="meta-item">{a['generation_date']}</span>
            </div>
        </div>'''

    def _build_executive_summary(self) -> str:
        """Build executive summary section."""
        sr = self.analysis['success_rates']
        best_model = max(sr.keys(), key=lambda m: sr[m]['rate'])
        best_rate = sr[best_model]['rate']

        cards_html = ''
        for i, model in enumerate(self.models):
            rate = sr[model]['rate']
            cards_html += f'''
            <div class="stat-card" style="background: linear-gradient(135deg, {self._get_model_color(i)} 0%, {self._get_model_color(i)}cc 100%);">
                <div class="value">{rate}%</div>
                <div class="label">{model}</div>
            </div>'''

        return f'''
        <div class="section">
            <h2 class="section-title">📊 Executive Summary</h2>
            <div class="stats-grid">
                {cards_html}
            </div>
            <div class="insight-card">
                <h4>🏆 Best Performer: {best_model}</h4>
                <p>Achieved {best_rate}% success rate across {self.analysis['total_images']} images.</p>
            </div>
        </div>'''

    def _build_success_rates_section(self) -> str:
        """Build success rates section."""
        sr = self.analysis['success_rates']

        progress_bars = ''
        for i, model in enumerate(self.models):
            rate = sr[model]['rate']
            color = self._get_model_color(i)
            progress_bars += f'''
            <div style="margin-bottom: 15px;">
                <div style="display: flex; justify-content: space-between; margin-bottom: 5px;">
                    <span><strong>{model}</strong></span>
                    <span>{sr[model]['successful']}/{sr[model]['total']} ({rate}%)</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: {rate}%; background: {color};">{rate}%</div>
                </div>
            </div>'''

        return f'''
        <div class="section">
            <h2 class="section-title">✅ Success Rates</h2>
            {progress_bars}
            <div class="chart-row">
                <div class="chart-container">
                    <h3>Success Rate Comparison</h3>
                    <canvas id="successChart"></canvas>
                </div>
            </div>
        </div>'''

    def _build_confidence_section(self) -> str:
        """Build confidence section."""
        cs = self.analysis['confidence_stats']

        table_rows = ''
        for model in self.models:
            stats = cs[model]
            table_rows += f'''
            <tr>
                <td><strong>{model}</strong></td>
                <td>{stats['average']}%</td>
                <td>{stats['median']}%</td>
                <td>{stats['low']}</td>
                <td>{stats['medium']}</td>
                <td>{stats['high']}</td>
            </tr>'''

        return f'''
        <div class="section">
            <h2 class="section-title">🎯 Confidence Analysis</h2>
            <table>
                <thead>
                    <tr>
                        <th>Model</th>
                        <th>Average</th>
                        <th>Median</th>
                        <th>Low (&lt;50%)</th>
                        <th>Medium (50-80%)</th>
                        <th>High (≥80%)</th>
                    </tr>
                </thead>
                <tbody>
                    {table_rows}
                </tbody>
            </table>
            <div class="chart-row">
                <div class="chart-container">
                    <h3>Confidence Distribution</h3>
                    <canvas id="confidenceChart"></canvas>
                </div>
                <div class="chart-container">
                    <h3>Confidence Levels by Model</h3>
                    <canvas id="confidenceLevelsChart"></canvas>
                </div>
            </div>
        </div>'''

    def _build_quranic_section(self) -> str:
        """Build Quranic detection section."""
        qs = self.analysis['quranic_stats']
        ss = self.analysis['surah_stats']

        # Find top surahs across all models
        all_surahs = set()
        for model_surahs in ss.values():
            all_surahs.update(model_surahs.keys())

        top_surahs = sorted(all_surahs,
                           key=lambda s: sum(ss[m].get(s, 0) for m in self.models),
                           reverse=True)[:10]

        surah_rows = ''
        for surah in top_surahs:
            row = f'<tr><td>{surah}</td>'
            for model in self.models:
                count = ss[model].get(surah, 0)
                row += f'<td>{count}</td>'
            row += '</tr>'
            surah_rows += row

        return f'''
        <div class="section">
            <h2 class="section-title">📖 Quranic Verse Detection</h2>
            <div class="chart-row">
                <div class="chart-container">
                    <h3>Quranic vs Non-Quranic</h3>
                    <canvas id="quranicChart"></canvas>
                </div>
                <div class="chart-container">
                    <h3>Top Detected Surahs</h3>
                    <canvas id="surahChart"></canvas>
                </div>
            </div>
            <h3 style="margin-top: 30px;">Surah Detection Breakdown</h3>
            <table id="surahTable">
                <thead>
                    <tr>
                        <th>Surah</th>
                        {''.join(f'<th>{m}</th>' for m in self.models)}
                    </tr>
                </thead>
                <tbody>
                    {surah_rows}
                </tbody>
            </table>
        </div>'''

    def _build_diversity_section(self) -> str:
        """Build text diversity section."""
        td = self.analysis['text_diversity']

        table_rows = ''
        for model in self.models:
            stats = td[model]
            table_rows += f'''
            <tr>
                <td><strong>{model}</strong></td>
                <td>{stats['unique_texts']}</td>
                <td>{stats['diversity_ratio']}%</td>
                <td>{stats['avg_length']}</td>
                <td>{stats['max_length']}</td>
            </tr>'''

        return f'''
        <div class="section">
            <h2 class="section-title">📝 Text Diversity</h2>
            <table>
                <thead>
                    <tr>
                        <th>Model</th>
                        <th>Unique Texts</th>
                        <th>Diversity Ratio</th>
                        <th>Avg Length</th>
                        <th>Max Length</th>
                    </tr>
                </thead>
                <tbody>
                    {table_rows}
                </tbody>
            </table>
            <div class="chart-row">
                <div class="chart-container">
                    <h3>Unique Text Count</h3>
                    <canvas id="diversityChart"></canvas>
                </div>
                <div class="chart-container">
                    <h3>Average Text Length</h3>
                    <canvas id="textLengthChart"></canvas>
                </div>
            </div>
        </div>'''

    def _build_complexity_section(self) -> str:
        """Build complexity section."""
        cx = self.analysis['complexity_stats']

        return f'''
        <div class="section">
            <h2 class="section-title">🎨 Complexity Analysis</h2>
            <div class="chart-row">
                <div class="chart-container">
                    <h3>Complexity Distribution</h3>
                    <canvas id="complexityChart"></canvas>
                </div>
                <div class="chart-container">
                    <h3>Average Complexity</h3>
                    <canvas id="complexityAvgChart"></canvas>
                </div>
            </div>
        </div>'''

    def _build_agreement_section(self) -> str:
        """Build cross-model agreement section."""
        ag = self.analysis['cross_model_agreement']

        return f'''
        <div class="section">
            <h2 class="section-title">🤝 Cross-Model Agreement</h2>
            <div class="stats-grid">
                <div class="stat-card" style="background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);">
                    <div class="value">{ag['all_agree']}</div>
                    <div class="label">All Models Agree</div>
                </div>
                <div class="stat-card" style="background: linear-gradient(135deg, #ecc94b 0%, #d69e2e 100%);">
                    <div class="value">{ag['partial']}</div>
                    <div class="label">Partial Agreement</div>
                </div>
                <div class="stat-card" style="background: linear-gradient(135deg, #f56565 0%, #e53e3e 100%);">
                    <div class="value">{ag['none_extracted']}</div>
                    <div class="label">All Failed</div>
                </div>
            </div>
            <div class="chart-row">
                <div class="chart-container">
                    <h3>Agreement Distribution</h3>
                    <canvas id="agreementChart"></canvas>
                </div>
            </div>
        </div>'''

    def _build_samples_section(self) -> str:
        """Build sample comparisons section."""
        samples = self.analysis['sample_comparisons']

        best_rows = ''
        for sample in samples['best_agreement'][:3]:
            best_rows += f'''<tr><td>{sample['filename']}</td>'''
            for model in self.models:
                text = sample['results'].get(model, '-')
                best_rows += f'<td>{text}</td>'
            best_rows += '</tr>'

        return f'''
        <div class="section">
            <h2 class="section-title">🔍 Sample Comparisons</h2>
            <h3>Best Agreement Examples</h3>
            <table>
                <thead>
                    <tr>
                        <th>File</th>
                        {''.join(f'<th>{m}</th>' for m in self.models)}
                    </tr>
                </thead>
                <tbody>
                    {best_rows}
                </tbody>
            </table>
        </div>'''

    def _build_footer(self) -> str:
        """Build footer section."""
        return f'''
        <div class="footer">
            <p>Generated by HatVision Benchmark Tool</p>
            <p>{self.analysis['generation_date']}</p>
        </div>
    </div>'''

    def _build_scripts(self, colors: Dict[str, str]) -> str:
        """Build JavaScript section."""
        sr = self.analysis['success_rates']
        cs = self.analysis['confidence_stats']
        qs = self.analysis['quranic_stats']
        td = self.analysis['text_diversity']
        cx = self.analysis['complexity_stats']
        ag = self.analysis['cross_model_agreement']
        ss = self.analysis['surah_stats']

        # Prepare data for charts
        model_labels = str(self.models)
        success_data = [sr[m]['rate'] for m in self.models]
        conf_avg_data = [cs[m]['average'] for m in self.models]
        conf_low = [cs[m]['low'] for m in self.models]
        conf_med = [cs[m]['medium'] for m in self.models]
        conf_high = [cs[m]['high'] for m in self.models]
        quranic_yes = [qs[m]['yes'] for m in self.models]
        quranic_no = [qs[m]['no'] for m in self.models]
        diversity_data = [td[m]['unique_texts'] for m in self.models]
        length_data = [td[m]['avg_length'] for m in self.models]
        complexity_avg = [cx[m]['average'] for m in self.models]
        color_list = [colors[m] for m in self.models]

        # Top surahs for chart
        all_surahs = set()
        for model_surahs in ss.values():
            all_surahs.update(model_surahs.keys())
        top_surahs = sorted(all_surahs,
                           key=lambda s: sum(ss[m].get(s, 0) for m in self.models),
                           reverse=True)[:6]

        surah_datasets = []
        for i, model in enumerate(self.models):
            data = [ss[model].get(s, 0) for s in top_surahs]
            surah_datasets.append({
                'label': model,
                'data': data,
                'backgroundColor': colors[model]
            })

        return f'''
    <script>
        // Dark mode toggle
        function toggleDarkMode() {{
            document.body.classList.toggle('dark-mode');
            const icon = document.getElementById('darkModeIcon');
            icon.textContent = document.body.classList.contains('dark-mode') ? '☀️' : '🌙';
        }}

        // PDF Export
        function exportPDF() {{
            const btn = event.target;
            const originalText = btn.innerHTML;
            btn.innerHTML = '⏳ Generating...';
            btn.disabled = true;

            const element = document.getElementById('report-content');
            const opt = {{
                margin: [10, 10, 10, 10],
                filename: 'HatVision_Benchmark_Report.pdf',
                image: {{ type: 'jpeg', quality: 0.92 }},
                html2canvas: {{ scale: 1.5, useCORS: true }},
                jsPDF: {{ unit: 'mm', format: 'a3', orientation: 'portrait' }}
            }};

            html2pdf().set(opt).from(element).save().then(() => {{
                btn.innerHTML = originalText;
                btn.disabled = false;
            }});
        }}

        // Charts
        const colors = {color_list};
        const labels = {model_labels};

        // Success Rate Chart
        new Chart(document.getElementById('successChart'), {{
            type: 'bar',
            data: {{
                labels: labels,
                datasets: [{{
                    label: 'Success Rate (%)',
                    data: {success_data},
                    backgroundColor: colors
                }}]
            }},
            options: {{ responsive: true, scales: {{ y: {{ beginAtZero: true, max: 100 }} }} }}
        }});

        // Confidence Chart
        new Chart(document.getElementById('confidenceChart'), {{
            type: 'bar',
            data: {{
                labels: labels,
                datasets: [{{
                    label: 'Average Confidence (%)',
                    data: {conf_avg_data},
                    backgroundColor: colors
                }}]
            }},
            options: {{ responsive: true }}
        }});

        // Confidence Levels Chart
        new Chart(document.getElementById('confidenceLevelsChart'), {{
            type: 'bar',
            data: {{
                labels: labels,
                datasets: [
                    {{ label: 'Low', data: {conf_low}, backgroundColor: '#f56565' }},
                    {{ label: 'Medium', data: {conf_med}, backgroundColor: '#ecc94b' }},
                    {{ label: 'High', data: {conf_high}, backgroundColor: '#48bb78' }}
                ]
            }},
            options: {{ responsive: true, scales: {{ x: {{ stacked: true }}, y: {{ stacked: true }} }} }}
        }});

        // Quranic Chart
        new Chart(document.getElementById('quranicChart'), {{
            type: 'bar',
            data: {{
                labels: labels,
                datasets: [
                    {{ label: 'Quranic', data: {quranic_yes}, backgroundColor: '#667eea' }},
                    {{ label: 'Non-Quranic', data: {quranic_no}, backgroundColor: '#a0aec0' }}
                ]
            }},
            options: {{ responsive: true, scales: {{ x: {{ stacked: true }}, y: {{ stacked: true }} }} }}
        }});

        // Surah Chart
        new Chart(document.getElementById('surahChart'), {{
            type: 'bar',
            data: {{
                labels: {list(top_surahs)},
                datasets: {surah_datasets}
            }},
            options: {{ responsive: true, indexAxis: 'y' }}
        }});

        // Diversity Chart
        new Chart(document.getElementById('diversityChart'), {{
            type: 'bar',
            data: {{
                labels: labels,
                datasets: [{{
                    label: 'Unique Texts',
                    data: {diversity_data},
                    backgroundColor: colors
                }}]
            }},
            options: {{ responsive: true }}
        }});

        // Text Length Chart
        new Chart(document.getElementById('textLengthChart'), {{
            type: 'bar',
            data: {{
                labels: labels,
                datasets: [{{
                    label: 'Average Length',
                    data: {length_data},
                    backgroundColor: colors
                }}]
            }},
            options: {{ responsive: true }}
        }});

        // Complexity Chart
        new Chart(document.getElementById('complexityChart'), {{
            type: 'radar',
            data: {{
                labels: ['Level 1', 'Level 2', 'Level 3', 'Level 4', 'Level 5'],
                datasets: [
                    {', '.join([f"{{ label: '{m}', data: {list(cx[m]['percentages'].values())}, borderColor: '{colors[m]}', backgroundColor: '{colors[m]}33' }}" for m in self.models])}
                ]
            }},
            options: {{ responsive: true }}
        }});

        // Complexity Average Chart
        new Chart(document.getElementById('complexityAvgChart'), {{
            type: 'polarArea',
            data: {{
                labels: labels,
                datasets: [{{
                    data: {complexity_avg},
                    backgroundColor: colors.map(c => c + '99')
                }}]
            }},
            options: {{ responsive: true }}
        }});

        // Agreement Chart
        new Chart(document.getElementById('agreementChart'), {{
            type: 'pie',
            data: {{
                labels: ['All Agree ({ag['all_agree']})', 'Partial ({ag['partial']})', 'All Failed ({ag['none_extracted']})'],
                datasets: [{{
                    data: [{ag['all_agree']}, {ag['partial']}, {ag['none_extracted']}],
                    backgroundColor: ['#48bb78', '#ecc94b', '#f56565']
                }}]
            }},
            options: {{ responsive: true }}
        }});

        // Initialize DataTables
        $(document).ready(function() {{
            if ($('#surahTable').length) {{
                $('#surahTable').DataTable({{
                    paging: false,
                    searching: true,
                    ordering: true,
                    info: false
                }});
            }}
        }});
    </script>
</body>
</html>'''


def find_latest_excel_files(directory: str, count: int = 3) -> List[str]:
    """
    Find the latest Excel files in a directory by modification time.

    Args:
        directory: Directory to search
        count: Number of files to return

    Returns:
        List of file paths sorted by modification time (newest first)
    """
    excel_files = []
    dir_path = Path(directory)

    if not dir_path.exists():
        raise ValueError(f"Directory not found: {directory}")

    for filepath in dir_path.rglob('*.xlsx'):
        if 'arabic_calligraphy_analysis' in filepath.name:
            excel_files.append((filepath, filepath.stat().st_mtime))

    # Sort by modification time (newest first)
    excel_files.sort(key=lambda x: x[1], reverse=True)

    return [str(f[0]) for f in excel_files[:count]]


def main():
    """Main entry point for the benchmark report generator."""
    parser = argparse.ArgumentParser(
        description='Generate benchmark reports from HatVision Excel outputs',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s --files output1.xlsx output2.xlsx output3.xlsx
  %(prog)s --dir data/output --count 3
  %(prog)s --dir data/output --output my_report.html
        '''
    )

    parser.add_argument(
        '--files', '-f',
        nargs='+',
        help='Excel files to analyze'
    )

    parser.add_argument(
        '--dir', '-d',
        type=str,
        help='Directory containing Excel files (will use latest files by date)'
    )

    parser.add_argument(
        '--count', '-c',
        type=int,
        default=3,
        help='Number of latest files to use when using --dir (default: 3)'
    )

    parser.add_argument(
        '--output', '-o',
        type=str,
        default='benchmark_report.html',
        help='Output HTML file path (default: benchmark_report.html)'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose output'
    )

    args = parser.parse_args()

    # Determine which files to analyze
    if args.files:
        excel_files = args.files
    elif args.dir:
        excel_files = find_latest_excel_files(args.dir, args.count)
    else:
        # Default: look in current directory or data/output
        for search_dir in ['.', 'data/output', '../data/output']:
            if Path(search_dir).exists():
                try:
                    excel_files = find_latest_excel_files(search_dir, args.count)
                    if excel_files:
                        break
                except:
                    continue
        else:
            print(f"{Fore.RED}Error: No Excel files found. Use --files or --dir to specify.{Style.RESET_ALL}")
            sys.exit(1)

    if len(excel_files) < 2:
        print(f"{Fore.RED}Error: At least 2 Excel files are required for comparison.{Style.RESET_ALL}")
        sys.exit(1)

    # Validate files exist
    for filepath in excel_files:
        if not Path(filepath).exists():
            print(f"{Fore.RED}Error: File not found: {filepath}{Style.RESET_ALL}")
            sys.exit(1)

    print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}HatVision Benchmark Report Generator{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
    print(f"\nAnalyzing {len(excel_files)} files:")
    for f in excel_files:
        print(f"  - {Path(f).name}")

    # Analyze
    analyzer = BenchmarkAnalyzer(excel_files, verbose=args.verbose)
    analysis = analyzer.analyze()

    # Generate report
    print(f"\n{Fore.CYAN}Generating HTML report...{Style.RESET_ALL}")
    generator = BenchmarkReportGenerator(analysis, args.output)
    output_path = generator.generate()

    print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}Report generated successfully!{Style.RESET_ALL}")
    print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
    print(f"\nOutput: {output_path}")
    print(f"\nOpen in browser to view the interactive report.")


if __name__ == '__main__':
    main()
