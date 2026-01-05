# Arabic Calligraphy Extractor (HatVision)

**Multi-AI Powered** Arabic calligraphy analysis tool - Text extraction from images and Quran verse detection using multiple AI providers.

> **v2.1.0** - Now with Custom API, Resume/Retry processing, and enhanced JSON parsing!

## Features

- **Multi-Provider AI Support**
  - **Claude AI (Anthropic)**: Opus, Sonnet, Haiku models
  - **Google Gemini (AI Studio)**: Gemini 3, 2.5, 2.0, 1.5 models
  - **Vertex AI (Google Cloud)**: Enterprise-grade Gemini access with higher quotas
  - **Ollama (Local)**: Run vision models locally - LLaVA, Llama 3.2 Vision, etc.
  - **Custom API**: OpenAI-compatible endpoints (Qwen, DeepSeek, etc.)
- **Resume/Retry Processing** (NEW!)
  - `--resume`: Continue processing unfinished batches
  - `--retry-errors`: Retry failed records
  - `--retry-incomplete`: Retry records with missing data
- **Parallel Processing**: Process multiple images concurrently with configurable workers
- **Retry Mechanism**: Automatic retry with exponential backoff for failed requests
- **Robust JSON Parsing**: Handles malformed responses, thinking tags, and escape issues
- Multiple image format support (JPEG, PNG, WebP, GIF, BMP, TIFF)
- AI-powered Arabic text extraction with Latin transliteration
- Automatic Turkish and English translation
- Quran verse detection and validation (114 surah database)
- Calligraphy complexity scoring (1-5 scale)
- Confidence level analysis with detailed criteria
- Professional Excel report generation with model name in filename
- Image metadata and technical information
- Progress tracking with colored CLI output
- Comprehensive error handling

## Requirements

- Python 3.8+
- **Choose at least one provider:**
  - Anthropic API Key (for Claude models) **OR**
  - Google API Key (for Gemini AI Studio) **OR**
  - GCP Project (for Vertex AI) **OR**
  - Ollama installed locally (for local models)

## Installation

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd HatVision
```

### 2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up your credentials

Copy `.env.example` to `.env` and configure your provider:

```bash
cp .env.example .env
```

## Provider Configuration

### Option 1: Claude AI (Anthropic)

```env
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```
Get API key: https://console.anthropic.com/settings/keys

```bash
python main.py --model claude-sonnet-4-20250514 --input-dir ./images
```

### Option 2: Google Gemini (AI Studio)

```env
GOOGLE_API_KEY=your_google_api_key_here
```
Get API key: https://aistudio.google.com/apikey

```bash
python main.py --model gemini-2.5-pro --input-dir ./images
```

### Option 3: Vertex AI (Google Cloud)

Higher quotas and enterprise features. Requires GCP project.

```env
VERTEX_PROJECT_ID=your-gcp-project-id
VERTEX_LOCATION=us-central1
```

**Setup:**
```bash
# Authenticate with GCP
gcloud auth application-default login

# Run with Vertex AI
python main.py --provider vertex --model gemini-2.5-pro --input-dir ./images
```

Or specify project via command line:
```bash
python main.py --provider vertex --model gemini-2.5-pro \
    --gcp-project your-project-id --gcp-location us-central1 \
    --input-dir ./images
```

### Option 4: Ollama (Local - No API Cost)

Run vision-language models locally. No internet required after model download.

**Setup:**
```bash
# Install Ollama (macOS)
brew install ollama

# Or download from https://ollama.ai

# Pull a vision model
ollama pull llava:13b

# Start Ollama server
ollama serve
```

**Run:**
```bash
python main.py --provider ollama --model llava:13b --input-dir ./images
```

```env
# Optional: Custom Ollama URL (default: http://localhost:11434)
OLLAMA_BASE_URL=http://localhost:11434
```

### Option 5: Custom API (OpenAI-Compatible)

Use any OpenAI-compatible API endpoint (Qwen, DeepSeek, custom deployments).

```env
# Test environment
CUSTOM_API_BASE_URL_TEST=https://your-api.test.example.com
# Production environment
CUSTOM_API_BASE_URL_PROD=https://your-api.example.com
CUSTOM_API_TOKEN=your_bearer_token_here
```

**Run:**
```bash
# Test environment (default)
python main.py --provider custom --model qwen3-235b-a22b --input-dir ./images

# Production environment
python main.py --provider custom --model qwen3-235b-a22b --custom-env prod --input-dir ./images
```

## Usage

### Basic Usage

```bash
python main.py --input-dir data/input
```

### Parallel Processing (Recommended)

Process multiple images concurrently for faster results:

```bash
python main.py --input-dir ./images -P -w 8
```

- `-P` or `--parallel`: Enable parallel processing
- `-w` or `--workers`: Number of parallel workers (default: 4)

### Full Example

```bash
python main.py \
  --provider google \
  --model gemini-2.5-pro \
  --input-dir /path/to/images \
  --output-dir /path/to/output \
  --parallel \
  --workers 8 \
  --max-tokens 4000 \
  --verbose
```

### Resume/Retry Processing

Continue interrupted processing or retry failed records:

```bash
# Resume: Process only unprocessed images
python main.py --input-dir ./images --resume results.xlsx --parallel

# Retry errors: Re-process records with errors
python main.py --input-dir ./images --retry-errors results.xlsx

# Retry incomplete: Re-process records with empty columns
python main.py --input-dir ./images --retry-incomplete results.xlsx

# Combined: Do all three in sequence
python main.py --input-dir ./images \
  --resume results.xlsx \
  --retry-errors results.xlsx \
  --retry-incomplete results.xlsx \
  --parallel
```

### Benchmark Report Generation

Generate comprehensive HTML comparison reports from multiple model outputs:

```bash
# Auto-detect latest 3 Excel files from output directory
python benchmark_report.py --dir data/output --count 3

# Specify exact files to compare
python benchmark_report.py --files model1.xlsx model2.xlsx model3.xlsx

# Custom output file name
python benchmark_report.py --dir data/output -o my_benchmark_report.html

# Verbose mode for detailed output
python benchmark_report.py --dir data/output -v
```

**Report Features:**
- Interactive HTML with Chart.js visualizations
- Success rate comparison across models
- Confidence level analysis
- Quranic verse detection statistics
- Text diversity metrics
- Cross-model agreement analysis
- Dark mode toggle
- PDF export functionality
- Sortable/searchable tables with DataTables

## Command Line Parameters

| Parameter | Short | Default | Description |
|-----------|-------|---------|-------------|
| `--input-dir` | `-i` | `data/input` | Folder containing image files |
| `--output-dir` | `-o` | `data/output` | Folder for Excel output |
| `--provider` | | auto-detect | AI provider: `anthropic`, `google`, `vertex`, `ollama` |
| `--model` | `-m` | `claude-sonnet-4-20250514` | AI model to use |
| `--max-tokens` | `-t` | `4000` | Maximum token count |
| `--batch-size` | `-b` | `5` | Images per batch |
| `--temperature` | | `0.3` | Model temperature (0-1) |
| `--parallel` | `-P` | `False` | Enable parallel processing |
| `--workers` | `-w` | `4` | Number of parallel workers |
| `--image-retries` | `-r` | `3` | Max retries for failed images |
| `--retry-base-delay` | | `2.0` | Base delay for exponential backoff |
| `--prompt-language` | `-p` | `en` | System prompt language: `en` or `tr` |
| `--verbose` | `-v` | `False` | Detailed log output |
| `--config` | `-c` | `config.yaml` | Configuration file path |
| `--gcp-project` | | | GCP Project ID (Vertex AI) |
| `--gcp-location` | | `us-central1` | GCP region (Vertex AI) |
| `--ollama-url` | | `http://localhost:11434` | Ollama API URL |
| `--custom-api-url` | | | Custom API endpoint URL |
| `--custom-api-token` | | | Custom API bearer token |
| `--custom-env` | | `test` | Custom API environment: `test` or `prod` |
| `--resume` | | | Resume: Excel file to continue from |
| `--retry-errors` | | | Retry: Excel file with error records |
| `--retry-incomplete` | | | Retry: Excel file with incomplete records |
| `--limit` | `-l` | `0` | Limit images to process (0=all) |

## Supported AI Models

### Claude AI (Anthropic)
| Model | Description | Best For |
|-------|-------------|----------|
| `claude-opus-4-20250514` | Most powerful | Complex calligraphy |
| `claude-sonnet-4-20250514` | Balanced (recommended) | General use |
| `claude-sonnet-4-5-20250929` | Latest Sonnet | General use |
| `claude-haiku-4-5-20251001` | Fast & economical | High volume |

### Google Gemini (AI Studio & Vertex AI)
| Model | Description | Best For |
|-------|-------------|----------|
| `gemini-3-pro-preview` | Latest preview | Cutting-edge |
| `gemini-2.5-pro` | Powerful & stable | Production |
| `gemini-2.0-flash-exp` | Very fast | Quick testing |
| `gemini-1.5-pro` | Balanced | General use |
| `gemini-1.5-flash` | Economical | High volume |

### Ollama (Local Models)
| Model | VRAM Required | Description |
|-------|---------------|-------------|
| `llava:7b` | ~8GB | Fast, medium quality |
| `llava:13b` | ~16GB | Good balance (recommended) |
| `llava:34b` | ~40GB | Best quality |
| `llama3.2-vision:11b` | ~12GB | Latest Llama vision |
| `moondream:1.8b` | ~4GB | Very lightweight |
| `minicpm-v:8b` | ~10GB | Efficient |

## Provider Comparison

| Feature | AI Studio | Vertex AI | Ollama |
|---------|-----------|-----------|--------|
| Rate Limit | 1,000 RPM | 1,500+ RPM | Unlimited |
| Daily Limit | 10,000 RPD | Very high | Unlimited |
| Cost | Pay-as-you-go | Pay-as-you-go | Free |
| Quota Increase | Difficult | Easy | N/A |
| Offline | No | No | Yes |
| Privacy | Cloud | Cloud | 100% Local |

## Output Format

The Excel file (`arabic_calligraphy_analysis_{model}_{timestamp}.xlsx`) contains:

| Column | Description |
|--------|-------------|
| File Name | Image file name |
| Arabic Text | Extracted Arabic text |
| Latin Transcription | Romanized transliteration |
| Turkish Translation | Turkish translation |
| English Translation | English translation |
| Is Quran Verse? | Yes/No |
| Surah Name (TR) | Turkish surah name |
| Surah Name (EN) | English surah name |
| Verse Number | Verse number/range |
| Confidence | 0.00-1.00 score |
| Complexity | 1-5 scale |
| Complexity Reasoning | Explanation |
| Reasoning (TR) | Turkish reasoning |
| Reasoning (EN) | English reasoning |
| Technical Notes (TR) | Turkish technical notes |
| Technical Notes (EN) | English technical notes |
| Image Format | File format |
| Image Size | Width x Height |
| File Size | In KB |
| Processing Date | Timestamp |

## Project Structure

```
HatVision/
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── config.yaml              # Configuration file
├── .env                     # Environment variables (create from .env.example)
├── main.py                  # Main application (1,500+ lines)
├── claude_api_client.py     # Claude API client
├── gemini_api_client.py     # Gemini AI Studio client
├── vertex_ai_client.py      # Vertex AI client
├── ollama_client.py         # Ollama local client
├── custom_api_client.py     # Custom OpenAI-compatible API client
├── json_parser.py           # Robust JSON parsing (thinking tag removal, escape fixes)
├── prompts.py               # Centralized AI prompts
├── image_processor.py       # Image processing
├── quran_validator.py       # Quran validation
├── excel_generator.py       # Excel generation (with resume/retry support)
├── utils.py                 # Utility functions
├── data/
│   ├── input/               # Input images
│   └── output/              # Excel outputs
└── logs/                    # Log files
```

**Total: ~8,800 lines of Python code**

## Configuration

Edit `config.yaml` to change default settings:

```yaml
api:
  default_provider: "google"  # anthropic, google, vertex, ollama
  default_gemini_model: "gemini-2.5-pro"
  default_ollama_model: "llava:13b"
  max_tokens: 4000
  temperature: 0.3
  prompt_language: "en"  # en or tr

processing:
  batch_size: 5
  parallel_enabled: false
  parallel_workers: 4
  image_retries: 3
  retry_base_delay: 2.0
  max_image_size_mb: 10
```

## Usage Examples

### Example 1: Quick analysis with Gemini

```bash
python main.py --model gemini-2.5-pro -i ~/calligraphy -v
```

### Example 2: High-speed parallel processing

```bash
python main.py --provider google --model gemini-1.5-flash \
    -i ./images -P -w 10 --batch-size 20
```

### Example 3: Enterprise with Vertex AI

```bash
python main.py --provider vertex --model gemini-2.5-pro \
    --gcp-project my-project -P -w 8 -i ./images
```

### Example 4: Free local processing with Ollama

```bash
# First time: pull the model
ollama pull llava:13b

# Run analysis
python main.py --provider ollama --model llava:13b \
    -i ./images -P -w 4 -v
```

### Example 5: Maximum quality with Claude Opus

```bash
python main.py --model claude-opus-4-20250514 \
    -i ./images --max-tokens 8000 -v
```

## Troubleshooting

### API/Connection Errors

| Error | Solution |
|-------|----------|
| `ANTHROPIC_API_KEY not found` | Add key to `.env` file |
| `GOOGLE_API_KEY not found` | Add key to `.env` file |
| `429 Quota Exceeded` | Wait for reset or use Vertex AI |
| `Cannot connect to Ollama` | Run `ollama serve` first |

### JSON Parse Errors

The application includes robust JSON parsing that handles most edge cases. If you still see parse errors:
1. Try with `--verbose` to see raw responses
2. The parser will extract fields even from malformed JSON

### Parallel Processing Issues

| Error | Solution |
|-------|----------|
| `Too many open files` | Reduce workers: `-w 8` |
| Rate limit errors | Reduce workers or add delays |

### Recommended Worker Counts

| Provider | Recommended Workers |
|----------|-------------------|
| AI Studio | 4-8 |
| Vertex AI | 8-15 |
| Ollama | 2-4 (depends on GPU) |

## License

This project is licensed under the MIT License.

## Acknowledgments

- Anthropic Claude AI
- Google Gemini & Vertex AI
- Ollama
- OpenPyXL library
- Pillow (PIL) library
