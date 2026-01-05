# Quick Start Guide

This guide will have you running Arabic Calligraphy Extractor in 5 minutes.

## Prerequisites

- Python 3.8 or higher
- Anthropic API key ([get it here](https://console.anthropic.com/settings/keys))

## 5-Minute Setup

### 1. Project Setup (2 minutes)

```bash
# Clone the repository
git clone <your-repo-url>
cd arabic-calligraphy-extractor

# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. API Key Setup (1 minute)

```bash
# Create .env file
cp .env.example .env

# Edit .env file
nano .env  # or your favorite editor
```

`.env` contents:
```env
ANTHROPIC_API_KEY=sk-ant-your-actual-api-key-here
```

### 3. Place Your Images (30 seconds)

```bash
# Copy your Arabic calligraphy images here:
cp /path/to/your/images/* data/input/
```

### 4. Run! (30 seconds)

```bash
python src/main.py
```

That's it!

## Viewing Results

When the program completes:
- Excel file will be in the `data/output/` folder
- File name: `arabic_calligraphy_analysis_YYYYMMDD_HHMMSS.xlsx`

## First Usage Tips

### For Best Results:

1. **High Quality Images**: We recommend minimum 800x800 pixels
2. **Clear Images**: Avoid blurry or low resolution images
3. **Supported Formats**: JPG, PNG, WEBP

### Model Selection:

```bash
# Fast and economical (recommended for beginners)
python src/main.py --model claude-haiku-4-5-20251001

# Balanced (default)
python src/main.py --model claude-sonnet-4-20250514

# Highest quality
python src/main.py --model claude-opus-4-20250514
```

## Common Issues

### "ANTHROPIC_API_KEY not found"
-> You forgot to create the `.env` file or the API key is incorrect

### "No valid images found in directory"
-> You forgot to add images to the `data/input/` folder

### "API connection failed"
-> Check your internet connection or API key

## Detailed Documentation

For more information, see [README.md](README.md).

## Help

Having issues? Open an issue or check the documentation!
