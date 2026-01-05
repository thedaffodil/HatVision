# Changelog

All notable changes are documented in this file.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) standard
and the project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.1.0] - 2025-01-03

### New Features

#### Benchmark Report Generator
- **`benchmark_report.py`**: Comprehensive HTML benchmark report generator
  - Multi-model comparison (2-4 models simultaneously)
  - Interactive HTML with Chart.js visualizations
  - DataTables integration for sortable/searchable tables
  - Cross-model agreement analysis
  - Surah detection statistics and Al-Fatiha bias analysis
  - Confidence calibration metrics
  - Complexity-based performance heatmaps
  - Dark mode toggle and PDF export
- Auto-detect Excel files by modification date
- Command-line interface with `--files` and `--dir` options

#### Resume/Retry Processing System
- **`--resume EXCEL_FILE`**: Continue processing from an existing Excel file
  - Reads processed filenames from Excel
  - Only processes unprocessed images
  - Appends new results to the existing file
- **`--retry-errors EXCEL_FILE`**: Retry records with processing errors
  - Finds records with "Processing error" in reasoning fields
  - Re-processes those images and updates the Excel
- **`--retry-incomplete EXCEL_FILE`**: Retry records with incomplete data
  - Checks all required columns (arabic_text, translations, confidence, etc.)
  - Re-processes records with empty columns
- All three modes can be combined in a single command

#### Custom API Provider (OpenAI-Compatible)
- Support for any OpenAI-compatible API endpoint
- Test/Production environment separation
  - `CUSTOM_API_BASE_URL_TEST` and `CUSTOM_API_BASE_URL_PROD` environment variables
  - `--custom-env` parameter (test/prod)
- Bearer token authentication
- Tested with Qwen 3 235B VL model

#### Enhanced JSON Parsing
- Robust multi-strategy JSON parser (`json_parser.py`)
- Thinking tag removal for reasoning models (`<think>`, `<thinking>`, `<thought>`, `<reasoning>`)
- Smart quote replacement (curly to straight)
- Unescaped newline fixing in JSON strings
- Aggressive repair mode for severely malformed JSON
- 5 parsing strategies with fallback

#### Centralized Prompts
- New `prompts.py` module for all AI prompts
- "CRITICAL JSON OUTPUT RULES" section for strict format compliance
- Both English and Turkish prompt versions
- Improved model instruction clarity

### Changes
- `excel_generator.py`: Added `read_existing_report()`, `get_error_records()`, `get_incomplete_records()`, `update_record()`, `append_records()` methods
- `main.py`: Added resume/retry logic and new CLI parameters
- `custom_api_client.py`: Added test/prod environment support
- Improved connection pooling for batch processing stability
- Better debug logging for API responses

### Bug Fixes
- Fixed batch processing hang at high image counts
- Fixed JSON parse errors with reasoning models
- Fixed unescaped newlines causing parse failures

---

## [2.0.0] - 2025-01-01

### New Features

#### Ollama Local Provider
- Run vision models locally without API costs
- Support for LLaVA, Llama 3.2 Vision, MoonDream, MiniCPM-V
- No internet required after model download
- Custom Ollama URL configuration

#### Vertex AI Enterprise
- Google Cloud Vertex AI integration
- Higher quotas than AI Studio
- GCP project and location configuration

### Changes
- Multi-provider architecture refactoring
- Unified API client interface

---

## [1.1.0] - 2025-12-20

### New Features

#### Multi-Provider AI Support
- **Google Gemini integration** - 4 new model support
  - gemini-2.0-flash-exp (Latest, experimental)
  - gemini-1.5-pro (Powerful and balanced)
  - gemini-1.5-flash (Fast and economical)
  - gemini-1.0-pro-vision (Vision optimized)
- **Automatic provider detection** - Detect provider from model name
- **Unified API interface** - Single interface, multiple providers

#### New Documentation
- **MODEL_COMPARISON.md** - Detailed model comparison
- **API_SETUP.md** - Step-by-step API setup guide
- Pricing guide
- Performance benchmarks

#### Improvements
- Gemini API client (`gemini_api_client.py`)
- Provider-agnostic architecture
- Enhanced error handling (safety filters, quota limits)
- Better cost optimization guidance

### Changes
- Updated `requirements.txt` - Added Google AI libraries
- Updated `.env.example` - Google API key template
- Updated `config.yaml` - Multi-provider configuration
- Updated `README.md` - Gemini usage examples
- Enhanced `utils.py` - Provider detection functions

### Documentation
- Model selection guide
- Cost optimization strategies
- Hybrid workflow examples
- API key security best practices

## [1.0.0] - 2025-12-20

### Initial Release

#### Added Features
- Claude AI integration (Opus, Sonnet, Haiku models)
- Multiple image format support (JPEG, PNG, WebP, GIF, BMP, TIFF)
- Arabic text extraction (OCR-like)
- Automatic Turkish translation
- Quran verse detection and validation
- Complete database of 114 surahs
- Automatic recognition of popular verses
- Detailed reasoning and analysis
- Professional Excel report generation
- Image metadata and technical information
- Parametric model selection
- Batch processing support
- Progress tracking
- Colored CLI output
- Comprehensive error handling
- Retry mechanism
- Logging system
- YAML configuration support
- Environment variable support

#### Documentation
- Comprehensive README.md
- QUICKSTART.md quick start guide
- Detailed code documentation
- Usage examples
- Troubleshooting guide

#### Developer Tools
- Test framework infrastructure
- Type hints and docstrings
- PEP 8 compliant code
- Modular architecture
- Dependency management
- .env file support
- Excel formatting best practices

### Known Limitations
- LibreOffice integration is optional (formulas not used)
- Maximum file size: 10 MB
- API rate limiting present

## [Future Releases]

### Planned (v2.2.0)
- [ ] OpenAI GPT-4 Vision support
- [ ] Azure OpenAI support
- [ ] Model ensemble (using multiple models)
- [ ] Automatic retry with different provider on failure

### Under Consideration (v3.0.0)
- [ ] PDF output support
- [ ] Image preprocessing (contrast enhancement, denoising)
- [ ] Web interface
- [ ] Database integration
- [ ] Histogram and chart support
- [ ] Automatic surah-verse matching algorithm
- [ ] OCR engine integration (Tesseract)
- [ ] Deep learning model training
- [ ] REST API endpoint
- [ ] Docker containerization
- [ ] Cloud deployment support
- [ ] Real-time processing
- [ ] Mobile app

### Completed Features (moved from planned)
- [x] Vertex AI integration ✓ (v2.0.0)
- [x] Parallel processing support ✓ (v2.0.0)
- [x] Multi-language support (English translation) ✓ (v1.0.0)
- [x] Custom API support ✓ (v2.1.0)
- [x] Resume/Retry processing ✓ (v2.1.0)
- [x] Confidence scoring improvements ✓ (v2.1.0)
