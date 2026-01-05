# Usage Examples

This documentation shows the usage of Arabic Calligraphy Extractor in different scenarios.

## Basic Usage

### Example 1: Simple Usage

```bash
# Run with default settings
python main.py
```

**What it does:**
- Processes all images in the `data/input/` folder
- Uses the `claude-sonnet-4-20250514` model
- Saves results to the `data/output/` folder

### Example 2: Different Input Folder

```bash
python main.py --input-dir ~/Desktop/calligraphy_art
```

**What it does:**
- Processes images in the specified folder
- Output still goes to `data/output/` folder

### Example 3: Different Output Folder

```bash
python main.py \
  --input-dir data/input \
  --output-dir ~/Desktop/results
```

## Resume/Retry Processing (NEW!)

### Example 4: Resume Interrupted Processing

```bash
# If processing was interrupted (e.g., 300 of 1000 images completed)
python main.py \
  --input-dir ~/large_collection \
  --resume data/output/arabic_calligraphy_analysis_gemini-2.5-pro_20250103.xlsx \
  --parallel \
  --workers 8
```

**What it does:**
- Reads the existing Excel file
- Finds which images have already been processed
- Only processes the remaining 700 images
- Appends new results to the existing Excel

### Example 5: Retry Failed Records

```bash
# Retry all records with "Processing error"
python main.py \
  --input-dir ~/images \
  --retry-errors results.xlsx \
  --verbose
```

**What it does:**
- Scans Excel for records with errors
- Re-processes those specific images
- Updates the existing rows in Excel (doesn't add duplicates)

### Example 6: Retry Incomplete Records

```bash
# Retry records with missing data (empty columns)
python main.py \
  --input-dir ~/images \
  --retry-incomplete results.xlsx
```

**What it does:**
- Finds records where any required column is empty
- Required columns: arabic_text, translations, reasoning, confidence
- Re-processes and updates those rows

### Example 7: Combined Resume + Retry

```bash
# Do everything in one command
python main.py \
  --input-dir ~/images \
  --resume results.xlsx \
  --retry-errors results.xlsx \
  --retry-incomplete results.xlsx \
  --parallel \
  --workers 8
```

**Execution order:**
1. First: Process unprocessed images (resume)
2. Then: Retry error records
3. Finally: Retry incomplete records

## Advanced Usage

### Example 8: Highest Quality (Opus Model)

```bash
python main.py \
  --model claude-opus-4-20250514 \
  --max-tokens 8000 \
  --input-dir data/input
```

**When to use:**
- When very detailed analysis is needed
- For complex calligraphy examples
- When highest accuracy is required

**Note:** Slower and more expensive

### Example 9: Fast and Economical (Haiku Model)

```bash
python main.py \
  --model claude-haiku-4-5-20251001 \
  --max-tokens 2000 \
  --batch-size 10
```

**When to use:**
- When you have many images
- When fast results are needed
- When budget is limited

**Note:** Faster and more economical but less detailed

### Example 10: Custom API (Qwen, DeepSeek, etc.)

```bash
# Using custom OpenAI-compatible API
python main.py \
  --provider custom \
  --model qwen3-235b-a22b \
  --custom-env test \
  --input-dir ~/images \
  --parallel
```

**Setup required:**
```env
# In .env file
CUSTOM_API_BASE_URL_TEST=https://your-api.test.example.com
CUSTOM_API_BASE_URL_PROD=https://your-api.example.com
CUSTOM_API_TOKEN=your_bearer_token
```

### Example 11: Detailed Log Output

```bash
python main.py --verbose
```

**Sample output:**
```
Modules initialized:
   • Model: claude-sonnet-4-20250514
   • Max Tokens: 4000
   • Temperature: 0.3

Processing: calligraphy_001.jpg
  Making API call (attempt 1/3)...
  API response received
  Quran Verse
  Fatiha - 1
```

## Shell Script Usage

### Example 7: Quick Start with Run.sh

```bash
# Simple usage
./run.sh

# With parameters
./run.sh --model claude-opus-4-20250514 --verbose

# Different folder
./run.sh --input-dir ~/Pictures/calligraphy
```

**Advantages:**
- Automatic virtual environment setup
- Automatic dependency installation
- Checks and warnings

## Usage Scenarios

### Scenario 1: Museum Collection

**Situation:** 100+ calligraphy artworks need to be cataloged

```bash
# Step 1: Prepare images
mkdir -p data/input/museum_collection
cp /path/to/museum/photos/* data/input/museum_collection/

# Step 2: Batch processing
python main.py \
  --input-dir data/input/museum_collection \
  --output-dir data/output/museum_catalog \
  --model claude-sonnet-4-20250514 \
  --batch-size 10
```

**Result:**
- All artworks are cataloged
- Surah and verse information is saved
- Excel report is generated

### Scenario 2: Research Project

**Situation:** Detailed analysis for academic work

```bash
python main.py \
  --input-dir data/research_samples \
  --model claude-opus-4-20250514 \
  --max-tokens 8000 \
  --verbose
```

**Features:**
- Highest accuracy
- Detailed reasoning
- Comprehensive technical notes

### Scenario 3: Quick Pre-Scan

**Situation:** Initial evaluation of a large collection

```bash
python main.py \
  --input-dir large_collection \
  --model claude-haiku-4-5-20251001 \
  --batch-size 20
```

**Usage:**
- Quick scan for initial filtering
- Identify Quran verses
- Separate for detailed analysis

### Scenario 4: Restoration Recording

**Situation:** Before/after restoration documentation

```bash
# Before restoration
python main.py \
  --input-dir restoration/before \
  --output-dir restoration/reports

# After restoration
python main.py \
  --input-dir restoration/after \
  --output-dir restoration/reports
```

## Excel Report Usage

### Report Analysis

When the Excel file is opened:

1. **Use Filters**
   - "Is Quran Verse?" → "Yes" filter
   - "Surah Name" → Select specific surah
   - "Confidence Level" → "High" filter

2. **Sorting**
   - Sort by surah name
   - Sort by file size
   - Sort by processing date

3. **Create Pivot Table**
   ```
   - Surah name → Rows
   - Verse count → Values (Count)
   - See most frequently used surahs
   ```

## Error Cases and Solutions

### Error 1: API Key Not Found

```bash
ERROR: ANTHROPIC_API_KEY not found or invalid.
```

**Solution:**
```bash
# 1. Create .env file
cp .env.example .env

# 2. Edit
nano .env

# 3. Add API key
ANTHROPIC_API_KEY=sk-ant-api03-your-key-here
```

### Error 2: Images Not Found

```bash
No valid images found in directory: data/input
```

**Solution:**
```bash
# Check if folder exists
ls data/input

# Add images
cp /path/to/images/*.jpg data/input/

# Check supported formats
# JPG, JPEG, PNG, WEBP, GIF, BMP, TIFF
```

### Error 3: API Rate Limit

```bash
Rate limit error, waiting 2s...
```

**Solution:**
```bash
# Reduce batch size
python main.py --batch-size 3

# Or adjust in config.yaml
# api:
#   max_retries: 5
#   retry_delay: 3
```

## Tips and Tricks

### Tip 1: Image Quality

```bash
# Optimize images first (optional)
# Using ImageMagick:
mogrify -resize 2048x2048\> *.jpg
mogrify -quality 90 *.jpg
```

### Tip 2: Batch Processing Strategy

```python
# For large collections
# 1. Test with small batch
python main.py --input-dir test_sample --batch-size 3

# 2. Check results

# 3. Process full collection
python main.py --input-dir full_collection --batch-size 10
```

### Tip 3: Using Config File

```yaml
# config.yaml
api:
  default_model: "claude-opus-4-20250514"
  max_tokens: 8000

processing:
  batch_size: 5
```

```bash
# Run
python main.py  # Reads from config.yaml
```

### Tip 4: Parallel Processing (Advanced)

```bash
# Split collection
mkdir -p batches/{1,2,3,4}
# Distribute files...

# Run in parallel (4 terminals)
python main.py --input-dir batches/1 --output-dir output/1 &
python main.py --input-dir batches/2 --output-dir output/2 &
python main.py --input-dir batches/3 --output-dir output/3 &
python main.py --input-dir batches/4 --output-dir output/4 &

# Merge results (in Excel)
```

## Demo Script Usage

### Quick Test

```bash
# Test modules
python demo.py
```

**What it does:**
- QuranValidator test
- ImageProcessor test
- API connection test
- System check

**Sample Output:**
```
Quran Validator Test
========================
1. Surah Info Test:
   Surah 1: Fatiha - 7 verses
   Surah 2: Bakara - 286 verses

QuranValidator tests completed!
```

## Performance Optimization

### Small Collection (< 20 images)

```bash
python main.py \
  --model claude-sonnet-4-20250514 \
  --batch-size 5
```

### Medium Collection (20-100 images)

```bash
python main.py \
  --model claude-sonnet-4-20250514 \
  --batch-size 10
```

### Large Collection (> 100 images)

```bash
python main.py \
  --model claude-haiku-4-5-20251001 \
  --batch-size 15
```

## Help and Support

### Help Command

```bash
python main.py --help
```

### Version Check

```bash
python main.py --version
```

### Detailed Log

```bash
python main.py --verbose 2>&1 | tee log.txt
```

These examples cover different use cases of the project. You can adjust parameters according to your own needs!
