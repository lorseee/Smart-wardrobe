# 🚀 Quick Start Guide

## For Developers (24-hour setup)

### 1️⃣ Install Dependencies (5 minutes)

```bash
# Install Python packages
pip install -r requirements.txt
```

### 2️⃣ Get Free Groq API Key (2 minutes)

1. Visit: https://console.groq.com
2. Sign up (free!)
3. Create API key
4. Copy `.env.example` to `.env`
5. Paste your API key in `.env`

```bash
cp .env.example .env
# Edit .env and add: GROQ_API_KEY=your_key_here
```

### 3️⃣ Process Dataset (5-10 minutes)

```bash
python data_processor.py
```

This will:
- Load all CSV files from `data/` folder
- Generate embeddings for ~3,000-5,000 products
- Store in `database/endee.json`

**Expected output:**
```
🚀 Starting data processing...
Loading embedding model...
Model loaded successfully!

Processing 21 categories for Men...
  Loading SHIRTS...
  Loading TROUSERS...
  ...

Inserting 4,523 products into Endee database...
✅ Successfully loaded 4,523 products!

📊 Database Statistics:
Total products: 4523
```

### 4️⃣ Run the App (1 minute)

```bash
streamlit run app.py
```

Opens at: http://localhost:8501

## 🎯 Testing the Features

### Test 1: Basic Semantic Search
- Search: "casual blue shirt"
- Expected: Shirts with blue color, casual style

### Test 2: AI Styling Advice
- Enable "Use AI Styling Advice" in sidebar
- Search: "formal outfit for interview"
- Expected: Products + AI-generated styling tips

### Test 3: Outfit Suggestions
- Click "View Details" on any item
- Scroll to "Complete the Look"
- Expected: Complementary items (tops with bottoms, etc.)

### Test 4: Filters
- Select Gender: Men
- Select Category: Tops
- Set price range: 1000-3000
- Search: "shirt"
- Expected: Only men's shirts in that price range

## 📝 Project Submission Checklist

✅ **Code Quality**
- [ ] All files have docstrings
- [ ] Code is well-commented
- [ ] No hardcoded paths

✅ **Features Implemented**
- [ ] Semantic Search ✓
- [ ] RAG (with Groq) ✓
- [ ] Agentic AI Workflow ✓
- [ ] Endee Database ✓

✅ **Documentation**
- [ ] README.md with setup instructions
- [ ] Architecture explanation
- [ ] API key instructions

✅ **GitHub**
- [ ] .gitignore (no API keys!)
- [ ] Clean commit history
- [ ] Demo screenshots (optional)

## 🐛 Troubleshooting

### Issue: "Database not found"
**Solution:** Run `python data_processor.py` first

### Issue: "GROQ_API_KEY not set"
**Solution:** 
1. Create `.env` file
2. Add: `GROQ_API_KEY=your_key`

### Issue: "Module not found"
**Solution:** `pip install -r requirements.txt`

### Issue: Images not loading
**Solution:** 
- Some image URLs may be broken
- This is normal for the Zara dataset
- App will show placeholder images

### Issue: Slow embedding generation
**Solution:**
- First run takes 5-10 minutes
- Subsequent runs use cached database
- Reduce dataset size if needed

## 💡 Demo Queries to Try

1. "comfortable shirt for summer"
2. "formal black dress"
3. "casual jeans under 2000"
4. "party outfit women"
5. "office wear blazer"
6. "trendy sneakers"
7. "elegant evening dress"

## 📊 Expected Performance

- **Search**: < 100ms
- **AI Response**: 1-2 seconds
- **Page Load**: < 1 second

## 🎓 Explaining the Project

### Semantic Search
"Uses Sentence Transformers to convert text into 384-dimensional vectors. Products and queries are compared using cosine similarity for intelligent matching."

### RAG
"Retrieves relevant products from the database, then uses Groq's LLM to generate contextual styling advice based on the retrieved items."

### Agentic AI
"Four specialized agents work together:
1. Intent Agent - understands what user wants
2. Retrieval Agent - finds matching products
3. Styling Agent - gives fashion advice
4. Outfit Agent - creates complete looks"

### Endee Database
"Lightweight JSON-based vector database storing product information and embeddings for fast similarity search."

## 🚀 GitHub Upload

```bash
# Initialize git
git init

# Add files
git add .

# Commit
git commit -m "Initial commit: Smart Wardrobe with Semantic Search, RAG, and Agentic AI"

# Create repo on GitHub, then:
git remote add origin https://github.com/yourusername/smart-wardrobe.git
git branch -M main
git push -u origin main
```

**IMPORTANT:** Make sure `.env` is in `.gitignore`!

## 🎉 You're Done!

Your smart wardrobe app is ready for submission! 🎊
