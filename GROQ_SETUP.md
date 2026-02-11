# 🔑 How to Get Your Free Groq API Key

Groq provides **FREE** ultra-fast LLM inference. You get **14,400 requests per day** on the free tier!

## Step-by-Step Guide

### 1. Visit Groq Console
Go to: **https://console.groq.com**

### 2. Sign Up
- Click "Sign Up" or "Get Started"
- You can sign up with:
  - Email
  - Google Account
  - GitHub Account

### 3. Verify Email
- Check your email inbox
- Click the verification link
- Complete verification

### 4. Access the Console
- Log in to https://console.groq.com
- You'll see the Groq dashboard

### 5. Create API Key
1. Click on **"API Keys"** in the left sidebar
2. Click **"Create API Key"** button
3. Give it a name (e.g., "Smart Wardrobe App")
4. Click **"Create"**
5. **IMPORTANT**: Copy the API key immediately!
   - It will only be shown once
   - Store it securely

### 6. Add to Your Project
1. In your project folder, copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Open `.env` file and add your key:
   ```
   GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```

3. Save the file

### 7. Test It!
Run this simple test:

```python
from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv('GROQ_API_KEY'))

response = client.chat.completions.create(
    model="llama-3.1-8b-instant",
    messages=[{"role": "user", "content": "Say hello!"}]
)

print(response.choices[0].message.content)
```

If it works, you'll see a response!

## Free Tier Limits

✅ **14,400 requests per day**
✅ **No credit card required**
✅ **Access to multiple models:**
- llama-3.1-8b-instant (recommended for this project)
- llama-3.1-70b-versatile
- mixtral-8x7b-32768
- gemma-7b-it

## Rate Limits

- **30 requests per minute** per model
- **14,400 requests per day** total
- **6,000 tokens per minute** per model

For our Smart Wardrobe app, this is MORE than enough!

## Models Available

### llama-3.1-8b-instant ⭐ (Recommended)
- **Speed**: Ultra-fast (~750 tokens/sec)
- **Quality**: Excellent for our use case
- **Context**: 8K tokens
- **Best for**: Intent extraction, styling advice, outfit composition

### llama-3.1-70b-versatile
- **Speed**: Fast
- **Quality**: Better reasoning
- **Context**: 8K tokens
- **Best for**: Complex queries, detailed analysis

### mixtral-8x7b-32768
- **Speed**: Fast
- **Quality**: Great
- **Context**: 32K tokens
- **Best for**: Long context tasks

## Troubleshooting

### "Invalid API Key"
- Make sure you copied the entire key
- Check for extra spaces
- Verify the key starts with `gsk_`

### "Rate Limit Exceeded"
- You've hit the daily limit (14,400 requests)
- Wait 24 hours or create a new account
- For production, consider paid tier

### "Connection Error"
- Check your internet connection
- Verify Groq is not down: https://status.groq.com

## Alternative: Running Without Groq

If you don't want to use Groq, the app still works with **limited features**:

1. Leave `GROQ_API_KEY` empty in `.env`
2. Disable "Use AI Styling Advice" in the sidebar
3. You'll still have:
   - ✅ Semantic search
   - ✅ Filtering
   - ✅ Product recommendations
   - ❌ AI styling advice (disabled)
   - ❌ Outfit descriptions (disabled)

## Why Groq?

1. **Fastest LLM inference** in the world (750 tokens/sec!)
2. **Completely FREE** for development
3. **No credit card** required
4. **Simple API** (same as OpenAI)
5. **Multiple models** to choose from

## Privacy & Security

✅ **Your API key is private** - never commit `.env` to GitHub
✅ **Groq doesn't train on your data**
✅ **All requests are encrypted**

## Need Help?

- **Groq Documentation**: https://console.groq.com/docs
- **Community Discord**: https://discord.gg/groq
- **Status Page**: https://status.groq.com

---

**🎉 That's it! You're ready to use ultra-fast AI in your Smart Wardrobe app!**
