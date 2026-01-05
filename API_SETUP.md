# API Setup Guide

This guide explains step-by-step how to obtain Claude AI and Google Gemini API keys and integrate them into the project.

## Quick Selection

You need to choose **at least one** of the two providers:

| Provider | Advantages | Disadvantages | Recommended |
|----------|------------|---------------|-------------|
| **Google Gemini** | • Free tier available<br>• Very economical<br>• Easy setup | • Not as powerful as Claude | For beginners |
| **Claude AI** | • Higher quality<br>• Better reasoning | • Prepaid credits required<br>• More expensive | For quality work |

**Our recommendation:** Get both! Choose based on your needs.

---

## Google Gemini API Setup

### Step 1: Google Account

Sign in with your Google account (Gmail account is sufficient).

### Step 2: Create API Key

1. **Go to Google AI Studio:**
   ```
   https://makersuite.google.com/app/apikey
   ```

2. **Click the "Create API Key" button**

3. **Select an existing Google Cloud project OR create a new project**
   - For a new project: "Create API key in new project"
   - For an existing project: Select the project name

4. **API key created!**
   - Copy it: Key starting with `AIza...`
   - Save it in a SECURE location

### Step 3: Add to .env File

```bash
# In the project folder
cp .env.example .env
nano .env  # or your favorite editor
```

Add to `.env` file:
```env
GOOGLE_API_KEY=AIzaSyC...your_actual_key_here...
```

### Step 4: Test

```bash
python src/main.py --model gemini-1.5-flash --input-dir data/input
```

### Free Limits (Gemini)

| Model | Daily Limit | Monthly Limit |
|-------|-------------|---------------|
| Gemini 1.5 Flash | 1,500 requests | 1 Million tokens |
| Gemini 1.5 Pro | 50 requests | 50,000 tokens |

**Note:** The free tier is generally sufficient for small-medium projects!

### Troubleshooting (Gemini)

**"API key not valid"**
```bash
# Check that the key is in the correct format
# Should start with AIza and be ~39 characters
echo $GOOGLE_API_KEY  # Linux/Mac
```

**"Quota exceeded"**
- You've exceeded your daily limit
- Wait 24 hours OR
- Add payment info to increase limit

**"Safety rating blocked"**
- Gemini safety filters may block some content
- Try using Claude instead

---

## Claude AI (Anthropic) Setup

### Step 1: Anthropic Account

1. **Go to Anthropic Console:**
   ```
   https://console.anthropic.com/
   ```

2. **Sign up / Sign in**
   - Register with email
   - Phone verification may be required

### Step 2: Create API Key

1. **Settings → API Keys**
   ```
   https://console.anthropic.com/settings/keys
   ```

2. **Click the "Create Key" button**

3. **Name your key** (e.g., "calligraphy-project")

4. **API key created!**
   - Copy it: Key starting with `sk-ant-api03-...`
   - **SHOWN ONLY ONCE** - save it immediately!

### Step 3: Add Credits

**IMPORTANT:** Prepaid credits are required to use the Claude API!

1. **Console → Billing**
   ```
   https://console.anthropic.com/settings/billing
   ```

2. **Click the "Buy credits" button**

3. **$5-10 is sufficient for initial testing**
   - Credit card information required
   - Credits are valid for 1 year

4. **Set up auto-reload** (optional)
   - Minimum balance: $5
   - Reload amount: $10

### Step 4: Add to .env File

```bash
# Edit the .env file
nano .env
```

Add:
```env
ANTHROPIC_API_KEY=sk-ant-api03-...your_actual_key_here...
```

### Step 5: Test

```bash
python src/main.py --model claude-sonnet-4-20250514 --input-dir data/input
```

### Cost Control (Claude)

**Check Credit Balance:**
```
https://console.anthropic.com/settings/billing
```

**Usage Tracking:**
- Each API call deducts from credits
- Real-time monitoring
- Email alerts can be configured

### Troubleshooting (Claude)

**"API key not valid"**
```bash
# Check that the key is in the correct format
# Should start with sk-ant-api03-
echo $ANTHROPIC_API_KEY  # Linux/Mac
```

**"Insufficient credits"**
- Your credit balance is depleted
- Console → Billing → Buy credits

**"Rate limit exceeded"**
- You're sending requests too fast
- Reduce batch size: `--batch-size 3`
- Increase retry delay (config.yaml)

---

## Using Both Providers

**Recommended:** Add API keys for both Claude and Gemini!

`.env` file:
```env
# Keys for both providers
ANTHROPIC_API_KEY=sk-ant-api03-...
GOOGLE_API_KEY=AIzaSyC...

# Which one to use depends on the model
```

**Usage:**
```bash
# Use Gemini
python src/main.py --model gemini-1.5-pro

# Use Claude
python src/main.py --model claude-sonnet-4-20250514
```

---

## Security Best Practices

### DO's

1. **Never share your API keys**
2. **Don't commit to Git**
   ```bash
   # .env is already in .gitignore
   cat .gitignore | grep .env
   ```
3. **Use environment variables**
4. **Rotate regularly** (every 3-6 months)

### DON'Ts

1. **Don't hardcode in code**
   ```python
   # WRONG
   api_key = "sk-ant-api03-..."

   # CORRECT
   api_key = os.getenv("ANTHROPIC_API_KEY")
   ```

2. **Don't add to public repos**
3. **Don't show in screenshots**
4. **Don't send via email**

### If Key is Leaked

**Immediate actions:**

1. **Revoke the key**
   - Anthropic Console → Settings → API Keys → Delete
   - Google AI Studio → Delete API Key

2. **Create a new key**

3. **Check billing**
   - There may be unauthorized usage

4. **Change password** (if you're unsure about account security)

---

## Cost Tracking

### Gemini Cost Tracking

1. **Google Cloud Console:**
   ```
   https://console.cloud.google.com/billing
   ```

2. **API Dashboard:**
   ```
   https://console.cloud.google.com/apis/dashboard
   ```

**Budget Alerts:**
- Cloud Console → Billing → Budgets
- Set monthly limit
- Receive email alerts

### Claude Cost Tracking

1. **Console Billing:**
   ```
   https://console.anthropic.com/settings/billing
   ```

2. **Real-time tracking:**
   - Current balance
   - Recent transactions
   - Token usage

**Auto-reload Settings:**
- Minimum: $5
- Reload: $10
- Maximum per month: Configurable

---

## First Usage Recommendations

### For Beginners

1. **Start with Gemini** (free)
   ```bash
   python src/main.py --model gemini-1.5-flash
   ```

2. **Test with 5-10 images**

3. **Evaluate the results**

4. **Switch to Claude if needed**
   ```bash
   # Load $5 credit
   python src/main.py --model claude-sonnet-4-20250514
   ```

### Budget-Friendly Strategy

```bash
# 1. Initial scan: Gemini (free/cheap)
python src/main.py --model gemini-1.5-flash --input-dir all_images

# 2. Important ones: Claude (quality)
python src/main.py --model claude-sonnet-4-20250514 --input-dir important_ones
```

---

## Help and Support

### Gemini Issues

- **Documentation:** https://ai.google.dev/docs
- **Support:** Google Cloud Console → Support
- **Community:** StackOverflow (tag: google-gemini)

### Claude Issues

- **Documentation:** https://docs.anthropic.com
- **Support:** https://support.anthropic.com
- **Discord:** Anthropic Discord server

### Project Issues

- **GitHub Issues:** Open an issue in the project repository
- **Email:** Send email to the maintainer

---

## Setup Checklist

Check before starting:

- [ ] Have a Google account (for Gemini)
- [ ] Have an Anthropic account (for Claude)
- [ ] At least one API key created
- [ ] `.env` file created
- [ ] API key added to `.env` file
- [ ] `pip install -r requirements.txt` executed
- [ ] Test command successful
- [ ] Credit/quota status checked

**All checked? You're ready!**

```bash
python src/main.py --input-dir data/input
```
