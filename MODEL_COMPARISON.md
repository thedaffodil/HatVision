# AI Model Comparison and Selection Guide

This documentation compares different AI providers and models and explains which to use in different situations.

## Quick Comparison Table

| Model | Provider | Speed | Quality | Cost | Recommended Use |
|-------|----------|-------|---------|------|-----------------|
| **claude-opus-4-20250514** | Anthropic | Slow | Best | Expensive | Critical, detailed analysis |
| **claude-sonnet-4-20250514** | Anthropic | Medium | Very Good | Medium | General use (recommended) |
| **claude-haiku-4-5-20251001** | Anthropic | Fast | Good | Cheap | Batch processing, pre-scan |
| **gemini-1.5-pro** | Google | Medium | Very Good | Cheap | Cost-performance balance |
| **gemini-1.5-flash** | Google | Very Fast | Good | Very Cheap | Large collections |
| **gemini-2.0-flash-exp** | Google | Fastest | Very Good | Very Cheap | Experimental, newest |

## Pricing Comparison

### Claude AI (Anthropic)

**Important:** API usage requires separate payment (not included in subscription)

| Model | Input (1M tokens) | Output (1M tokens) | 100 Images (~500K tokens) |
|-------|-------------------|--------------------|-----------------------------|
| Opus 4 | $15.00 | $75.00 | ~$7.50 |
| Sonnet 4 | $3.00 | $15.00 | ~$1.50 |
| Haiku 4.5 | $0.80 | $4.00 | ~$0.40 |

**Payment Method:**
- Prepaid credits (load before use)
- Credits expire after 1 year
- Auto-reload can be set up

**Get API Key:**
https://console.anthropic.com/settings/keys

### Google Gemini

**Advantage:** Low-cost or free tier available for API usage

| Model | Input (1M tokens) | Output (1M tokens) | 100 Images (~500K tokens) | Free Limit |
|-------|-------------------|--------------------|-----------------------------|------------|
| Gemini 1.5 Pro | $1.25 | $5.00 | ~$0.62 | 50 req/day |
| Gemini 1.5 Flash | $0.075 | $0.30 | ~$0.04 | 1500 req/day |
| Gemini 2.0 Flash | $0.10 | $0.40 | ~$0.05 | Experimental |

**Payment Method:**
- Free tier available
- Pay-as-you-go
- Google Cloud billing

**Get API Key:**
https://makersuite.google.com/app/apikey

## Which Model to Use When?

### Scenario 1: First Time Trying

**Recommendation:** `gemini-1.5-flash` (Free tier)

```bash
python src/main.py --model gemini-1.5-flash --input-dir test_samples
```

**Why:**
- Free daily limit (1500 requests)
- Very fast
- Sufficient quality
- No cost risk

### Scenario 2: Small Collection (< 50 images)

**Recommendation:** `claude-sonnet-4-20250514` or `gemini-1.5-pro`

```bash
# Claude - higher quality
python src/main.py --model claude-sonnet-4-20250514

# Gemini - more economical
python src/main.py --model gemini-1.5-pro
```

**Cost Comparison (50 images):**
- Claude Sonnet: ~$0.75
- Gemini Pro: ~$0.31

### Scenario 3: Medium Collection (50-200 images)

**Recommendation:** `gemini-1.5-pro` (cost-quality balance)

```bash
python src/main.py --model gemini-1.5-pro --batch-size 10
```

**Cost:**
- 100 images: ~$0.62
- 200 images: ~$1.24

### Scenario 4: Large Collection (> 200 images)

**Recommendation:** `gemini-1.5-flash` (very economical)

```bash
python src/main.py \
  --model gemini-1.5-flash \
  --batch-size 15 \
  --input-dir large_collection
```

**Cost:**
- 500 images: ~$0.20
- 1000 images: ~$0.40

### Scenario 5: Critical Project / Research

**Recommendation:** `claude-opus-4-20250514` (highest quality)

```bash
python src/main.py \
  --model claude-opus-4-20250514 \
  --max-tokens 8000 \
  --verbose
```

**When:**
- Academic research
- Museum cataloging
- Restoration documentation
- 100% accuracy is critical

**Cost:**
- Higher but quality guaranteed
- 100 images: ~$7.50

### Scenario 6: Hybrid Approach (Recommended!)

**Strategy:** Initial scan with cheap model, detail with expensive model

```bash
# Step 1: Scan entire collection with Gemini Flash
python src/main.py \
  --model gemini-1.5-flash \
  --input-dir all_images \
  --output-dir first_pass

# Step 2: Detailed analysis of Quran verses with Sonnet
python src/main.py \
  --model claude-sonnet-4-20250514 \
  --input-dir quran_verses_only \
  --output-dir detailed_analysis
```

**Advantages:**
- Cost optimization
- Get high quality when needed
- Fast initial scan

## Performance Comparison

### Speed (Estimated time for 100 images)

| Model | Average Time | Batch 5 | Batch 10 |
|-------|--------------|---------|----------|
| Claude Opus | ~45 min | ~50 min | ~40 min |
| Claude Sonnet | ~25 min | ~30 min | ~22 min |
| Claude Haiku | ~15 min | ~18 min | ~13 min |
| Gemini Pro | ~20 min | ~24 min | ~18 min |
| Gemini Flash | ~8 min | ~10 min | ~7 min |
| Gemini 2.0 Flash | ~6 min | ~8 min | ~5 min |

### Accuracy (Arabic Text Extraction)

| Model | Arabic OCR | Turkish Translation | Quran Detection | Overall Score |
|-------|------------|---------------------|-----------------|---------------|
| Claude Opus | 98% | 95% | 97% | Excellent |
| Claude Sonnet | 95% | 93% | 94% | Very Good |
| Claude Haiku | 90% | 88% | 89% | Good |
| Gemini 1.5 Pro | 94% | 91% | 92% | Very Good |
| Gemini 1.5 Flash | 89% | 86% | 87% | Good |
| Gemini 2.0 Flash | 93% | 90% | 91% | Very Good |

*Note: These values are estimates and may vary based on image quality*

## Special Cases

### Low Quality Images

**Recommendation:** `claude-opus-4-20250514`

Opus performs better with low resolution, blurry, or damaged images.

### Very Detailed Calligraphy

**Recommendation:** `claude-sonnet-4-20250514` or `gemini-1.5-pro`

Medium-high quality models are recommended for complex calligraphy compositions.

### Simple Basmala/Short Texts Only

**Recommendation:** `gemini-1.5-flash`

The fastest and cheapest model is sufficient for simple, short texts.

## Cost Optimization Tips

### 1. Batch Size Optimization

```bash
# Small batch for slow models
python src/main.py --model claude-opus-4-20250514 --batch-size 3

# Large batch for fast models
python src/main.py --model gemini-1.5-flash --batch-size 20
```

### 2. Max Tokens Setting

```bash
# Low for simple analysis
python src/main.py --max-tokens 2000

# High for detailed analysis
python src/main.py --max-tokens 8000
```

### 3. Hybrid Workflow

1. Initial scan: Gemini Flash (cheap)
2. Quran verses: Sonnet (quality)
3. Uncertain cases: Opus (best)

## Our Recommendations

### Individual Users

**Beginner:** Gemini 1.5 Flash (free tier)
**Normal Use:** Gemini 1.5 Pro ($1/100 images)
**Quality Work:** Claude Sonnet ($1.50/100 images)

### Academic / Research

**Standard:** Claude Sonnet 4
**Critical:** Claude Opus 4
**Bulk Scan:** Gemini Flash + Manual verification

### Corporate / Museum

**Pre-Scan:** Gemini 1.5 Flash
**Main Cataloging:** Claude Sonnet 4
**Special Artworks:** Claude Opus 4
**Verification:** Human expert

## Sample Budget Planning

### Small Project (100 images)

| Option | Model | Cost | Time |
|--------|-------|------|------|
| Economic | Gemini Flash | $0.04 | ~10 min |
| Balanced | Gemini Pro | $0.62 | ~24 min |
| Quality | Claude Sonnet | $1.50 | ~30 min |
| Premium | Claude Opus | $7.50 | ~50 min |

### Medium Project (500 images)

| Option | Model | Cost | Time |
|--------|-------|------|------|
| Economic | Gemini Flash | $0.20 | ~40 min |
| Balanced | Gemini Pro | $3.10 | ~2 hours |
| Quality | Claude Sonnet | $7.50 | ~2.5 hours |

### Large Project (2000 images)

| Option | Model | Cost | Time |
|--------|-------|------|------|
| Economic | Gemini Flash | $0.80 | ~2.5 hours |
| Balanced | Gemini Pro | $12.40 | ~8 hours |
| Hybrid | Flash + Sonnet | $5.00 | ~4 hours |

## Model Switching

You can process the same collection with different models and compare:

```bash
# 1. Process with Gemini
python src/main.py --model gemini-1.5-flash --output-dir results/gemini

# 2. Process with Claude
python src/main.py --model claude-sonnet-4-20250514 --output-dir results/claude

# 3. Compare results
```

## Conclusion

**General Advice:**

- **Daily use:** Gemini 1.5 Pro
- **Quality priority:** Claude Sonnet 4
- **Batch processing:** Gemini 1.5 Flash
- **Critical projects:** Claude Opus 4

**Remember:** The most expensive model isn't always the best choice. Choose the model that fits your needs!
