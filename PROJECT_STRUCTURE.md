# Project Structure

This documentation explains all folder and file structures of the Arabic Calligraphy Extractor project.

## Directory Tree

```
HatVision/
│
├── README.md                  # Main documentation
├── QUICKSTART.md             # Quick start guide
├── CHANGELOG.md              # Version history
├── EXAMPLES.md               # Usage examples
├── PROJECT_STRUCTURE.md      # This file
├── API_SETUP.md              # API setup guide
├── MODEL_COMPARISON.md       # Model comparison guide
├── CONTRIBUTING.md           # Contributing guide
├── LICENSE                   # MIT License
├── requirements.txt          # Python dependencies
├── setup.py                  # Package installation script
├── config.yaml               # Configuration file
├── .env.example              # Example environment file
├── .gitignore                # Git ignore rules
├── run.sh                    # Easy run script
├── demo.py                   # Demo and test script
│
├── main.py                   # Main application (1,500+ lines)
├── benchmark_report.py       # Benchmark report generator (1,200+ lines)
├── claude_api_client.py      # Claude API client (Anthropic)
├── gemini_api_client.py      # Gemini API client (Google AI Studio)
├── vertex_ai_client.py       # Vertex AI client (Google Cloud)
├── ollama_client.py          # Ollama local client
├── custom_api_client.py      # Custom OpenAI-compatible API client
├── json_parser.py            # Robust JSON parsing (5 strategies)
├── prompts.py                # Centralized AI prompts
├── image_processor.py        # Image processing
├── quran_validator.py        # Quran validation (114 surahs)
├── excel_generator.py        # Excel generation + resume/retry support
├── utils.py                  # Utility functions
├── __init__.py               # Package init
├── test_basic.py             # Basic unit tests
│
├── data/                     # Data folders
│   ├── input/                  # Input images (in gitignore)
│   │   └── .gitkeep
│   └── output/                 # Output files (in gitignore)
│       └── .gitkeep
│
└── logs/                     # Log files (in gitignore)
```

**Total: ~8,800 lines of Python code**

## Main Files

### Documentation

| File | Description |
|------|-------------|
| `README.md` | Comprehensive project documentation, installation and usage guide |
| `QUICKSTART.md` | 5-minute quick start guide |
| `CONTRIBUTING.md` | Contribution rules and guidelines |
| `CHANGELOG.md` | Version history and changes |
| `LICENSE` | MIT license |

### Configuration

| File | Description |
|------|-------------|
| `config.yaml` | Main configuration file (model, API, processing settings) |
| `.env.example` | Example environment file (for API key) |
| `.env` | Actual environment file (not in git, you need to create it) |
| `requirements.txt` | Python package dependencies |
| `setup.py` | Package installation and distribution configuration |
| `.gitignore` | Git ignore rules |

### Executable Scripts

| File | Description |
|------|-------------|
| `run.sh` | Bash script - automatic setup and run |
| `demo.py` | Python demo script - quick test |

## Source Code Modules

### `benchmark_report.py` (1,200+ lines)
**Benchmark report generator**

- Multi-model comparison analysis
- HTML report generation with Chart.js
- DataTables integration for sortable tables
- Cross-model agreement analysis
- Surah detection statistics
- Confidence calibration metrics

**Key Classes:**
- `BenchmarkAnalyzer`: Data analysis from Excel files
- `HTMLReportGenerator`: Interactive HTML report creation

**Features:**
- Auto-detect Excel files by date
- Compare 2-4 models simultaneously
- Dark mode toggle
- PDF export functionality
- Detailed statistical analysis

**Usage:**
```bash
python benchmark_report.py --dir data/output --count 3
python benchmark_report.py --files model1.xlsx model2.xlsx model3.xlsx
```

---

### `main.py` (1,500+ lines)
**Main application file**

- CLI argument parsing (25+ parameters)
- Workflow orchestration
- Progress tracking
- Error handling
- Summary reporting
- **Resume/Retry processing system**
- Parallel processing with ThreadPoolExecutor

**Key Classes:**
- `CalligraphyExtractor`: Main processing class
  - `run()`: Normal processing
  - `run_resume()`: Resume from existing Excel
  - `run_retry_errors()`: Retry error records
  - `run_retry_incomplete()`: Retry incomplete records

**Usage:**
```bash
python main.py --input-dir data/input
python main.py --resume results.xlsx --retry-errors results.xlsx
```

### `custom_api_client.py`
**OpenAI-compatible API client**

**Classes:**
- `CustomAPIClient`: Communication with custom API endpoints

**Features:**
- OpenAI chat completions format
- Test/Prod environment support
- Bearer token authentication
- Connection pooling with retries
- Thinking tag removal (for reasoning models)
- Tested with Qwen 3 235B VL

### `json_parser.py` (600+ lines)
**Robust JSON parsing module**

**Features:**
- 5 parsing strategies with fallback
- Thinking tag removal (`<think>`, `<thinking>`, `<thought>`, `<reasoning>`)
- Markdown code block extraction
- Smart quote replacement (curly → straight)
- Unescaped newline fixing
- Aggressive repair mode
- Python-to-JSON conversion (True → true, None → null)

### `prompts.py`
**Centralized AI prompts**

**Functions:**
- `get_system_prompt(language)`: Get system prompt by language
- `get_english_system_prompt()`: English prompt
- `get_turkish_system_prompt()`: Turkish prompt
- `get_user_instruction()`: User instruction

**Features:**
- "CRITICAL JSON OUTPUT RULES" section
- Detailed analysis instructions (9 tasks)
- Confidence calculation guide
- Complexity level definitions

### `gemini_api_client.py`
**Google Gemini API integration module**

**Classes:**
- `GeminiAPIClient`: Communication with Google Gemini API

**Features:**
- PIL Image support
- API request handling
- Safety settings configuration
- Retry mechanism
- Error handling (quota, safety filters)
- JSON response parsing
- Connection testing

**Supported Models:**
- gemini-2.0-flash-exp
- gemini-1.5-pro
- gemini-1.5-flash
- gemini-1.0-pro-vision

### `claude_api_client.py`
**Claude API integration module**

**Classes:**
- `ClaudeAPIClient`: Communication with Claude API

**Features:**
- Base64 image encoding
- API request handling
- Retry mechanism
- Error handling
- JSON response parsing
- Connection testing

**Supported Models:**
- claude-opus-4-20250514
- claude-sonnet-4-20250514
- claude-sonnet-4-5-20250929
- claude-haiku-4-5-20251001

### `image_processor.py`
**Image processing module**

**Classes:**
- `ImageProcessor`: Image processing and metadata extraction

**Features:**
- Multi-format support (JPEG, PNG, WebP, GIF, BMP, TIFF)
- Image validation
- Metadata extraction (EXIF, dimensions, file size)
- Resizing (optional)
- Thumbnail generation
- Batch info summary

### `quran_validator.py`
**Quran validation module**

**Classes:**
- `QuranValidator`: Surah and verse validation

**Data:**
- Complete database of 114 surahs
- Verse counts
- Frequently used verses (Ayat al-Kursi, Ikhlas, etc.)

**Features:**
- Surah number validation
- Verse number validation
- Surah name parsing (Turkish)
- Common verse detection
- Verse context information

### `excel_generator.py` (1,280+ lines)
**Excel report generation module**

**Classes:**
- `ExcelGenerator`: Professional Excel reports

**Features:**
- Multi-column formatting (23 columns)
- Color coding (conditional)
- Border styling
- Auto column width adjustment
- Header freezing
- Auto filters
- Summary statistics sheet
- **Resume/Retry support methods:**
  - `read_existing_report()`: Read Excel data
  - `get_error_records()`: Find error records
  - `get_incomplete_records()`: Find incomplete records
  - `update_record()`: Update specific row
  - `append_records()`: Append new records

**Excel Columns:**
1. File Name
2. Arabic Text
3. Latinized Transcription
4. Turkish Translation
5. English Translation
6. Is Quran Verse?
7. Surah Name (Turkish)
8. Surah Name (English)
9. Verse Number
10. Reasoning (Turkish)
11. Reasoning (English)
12. Confidence Level
13. Calligraphy Complexity
14. Complexity Reasoning
15. Image Format
16. Image Resolution
17. File Size (KB)
18. Color Mode
19. Megapixels
20. Aspect Ratio
21. Technical Notes (Turkish)
22. Technical Notes (English)
23. Processing Date

### `utils.py`
**Utility functions module**

**Functions:**
- `load_config()`: Load YAML config
- `setup_logging()`: Logging configuration
- `print_banner()`: CLI banner
- `print_progress_bar()`: Progress bar
- `validate_api_key()`: API key validation
- `validate_model_name()`: Model name validation
- `format_file_size()`: File size formatting
- `get_timestamp()`: Timestamp generation
- `print_summary()`: Processing summary

**Classes:**
- `ProgressTracker`: Progress tracking

## Data Flow

```
1. Input:
   data/input/*.{jpg,png,webp,...}

2. Processing:
   Image → ImageProcessor → Metadata
   Image → ClaudeAPI → Analysis
   Analysis → QuranValidator → Verification

3. Output:
   All Data → ExcelGenerator → .xlsx
   data/output/arabic_calligraphy_analysis_TIMESTAMP.xlsx
```

## Test Structure (`tests/`)

### `test_basic.py`
**Basic unit tests**

**Test Classes:**
- `TestQuranValidator`: QuranValidator tests
- `TestUtils`: Utility function tests

**Running:**
```bash
python -m pytest tests/
```

## Configuration File (`config.yaml`)

### Sections:

1. **api**: Claude API settings
   - default_model
   - max_tokens
   - temperature
   - timeout
   - max_retries

2. **processing**: Processing settings
   - batch_size
   - supported_formats
   - max_image_size_mb
   - resize settings

3. **output**: Output settings
   - excel_filename
   - sheet_name
   - formatting options

4. **prompts**: AI prompt templates
   - system_prompt

5. **logging**: Log settings
   - level
   - file
   - format

## Dependencies

### Core Dependencies

| Package | Version | Usage |
|---------|---------|-------|
| anthropic | >=0.40.0 | Claude API client |
| python-dotenv | >=1.0.0 | Environment variables |
| PyYAML | >=6.0.1 | YAML config parsing |

### Image Processing

| Package | Version | Usage |
|---------|---------|-------|
| Pillow | >=10.0.0 | Image manipulation |

### Data & Excel

| Package | Version | Usage |
|---------|---------|-------|
| openpyxl | >=3.1.0 | Excel file creation |
| pandas | >=2.0.0 | Data manipulation |

### Utilities

| Package | Version | Usage |
|---------|---------|-------|
| tqdm | >=4.65.0 | Progress bars |
| colorama | >=0.4.6 | Colored terminal output |

## Entry Points

### Command Line

```bash
# Main application
python src/main.py [OPTIONS]

# Demo
python demo.py

# Shell script
./run.sh [OPTIONS]
```

### Python Import

```python
from claude_api_client import ClaudeAPIClient
from image_processor import ImageProcessor
from quran_validator import QuranValidator
from excel_generator import ExcelGenerator
```

## Notes

- Virtual environment usage is recommended
- `.env` file is ignored in git
- `data/input/` and `data/output/` folders are ignored in git
- Tests run with `pytest`
- Code follows PEP 8 standard
- Type hints are used
- Docstrings are in Google format
