# 👔 Smart Wardrobe - AI-Powered Fashion Search

> An intelligent fashion discovery app using **Semantic Search**, **RAG**, **Agentic AI**, and **Endee Vector Database**

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.31.0-red.svg)
![FAISS](https://img.shields.io/badge/FAISS-Vector%20Search-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

---

## 🎯 Project Overview

Smart Wardrobe is an AI-powered fashion search application that helps users discover clothing items using natural language queries. Unlike traditional keyword-based search, it understands context and meaning through semantic embeddings.

### ✨ Key Features
- 🔍 **Semantic Search** - Natural language understanding (e.g., "casual blue shirt for summer")
- 🤖 **AI Styling Advice** - Personalized recommendations powered by Groq AI
- 👔 **Smart Outfit Suggestions** - Complete outfit combinations automatically
- 🎨 **Color-Aware Search** - Strict color filtering with intelligent fallbacks
- 🗄️ **Endee Vector Database** - Fast similarity search with FAISS backend
- ⚡ **Real-time Results** - Sub-second query performance

(Disclaimer: There are some broken image links as well due to the dataset.)

## 🚀 Quick Start

### 1️ Clone Repository
```bash
git clone https://github.com/YOUR_USERNAME/smart-wardrobe.git
cd smart-wardrobe
```

### 2️ Install Dependencies
```bash
pip install -r requirements.txt
```

### 3️ Get Free Groq API Key
1. Visit [console.groq.com](https://console.groq.com)
2. Sign up (no credit card!)
3. Create API key
4. Add to `.env`:
```bash
cp .env.example .env
# Edit .env and add: GROQ_API_KEY=your_key_here
```

### 4 Add Dataset
Place Zara dataset in `data/` folder:
```
data/
├── Men/Men/*.csv
└── Women/Women/*.csv
```
**Dataset**: [Kaggle - Zara Dataset](https://www.kaggle.com/datasets/abhinavtyagi2708/zara-dataset-men-and-women-clothing)

###  Process Data
```bash
python data_processor.py  # Takes 5-10 minutes
```

###  Run App
```bash
streamlit run app.py
```
Open: `http://localhost:8501`

---

## Architecture

```
User Query → Sentence Transformer → 384-dim Vector
                                         ↓
                                   Endee Database
                                   (FAISS Index)
                                         ↓
                               Vector Similarity Search
                                         ↓
                                   Top-K Results
                                         ↓
                                  RAG + AI Agents
                                         ↓
                              Display with Styling Tips
```

### Tech Stack
- **Frontend**: Streamlit
- **Database**: Endee (FAISS-powered vector DB)
- **Embeddings**: Sentence Transformers (`all-MiniLM-L6-v2`)
- **LLM**: Groq AI (Llama 3.1)
- **Language**: Python 3.8+

---

##  Key Technologies

### 1. Endee Vector Database

Custom vector database implementation using FAISS for ultra-fast similarity search.

**Features:**
- Stores 384-dimensional product embeddings
- Cosine similarity search (<50ms)
- Persistent storage (FAISS + Pickle)
- Metadata filtering support

**Usage:**
```python
from endee_db import EndeeDB

db = EndeeDB()
db.insert(products)  # Store with embeddings
results = db.search(query_embedding, top_k=20)
```

### 2. Semantic Search

Converts text to vectors and finds similar items by meaning, not just keywords.

**Example:**
```
Query: "casual shirt"
✓ "Relaxed Cotton Shirt" (95%)
✓ "Informal Button-down" (87%)
✓ "Laid-back Polo" (82%)
```

### 3. RAG (Retrieval Augmented Generation)

1. Retrieve products from Endee
2. Pass context to Groq LLM
3. Generate personalized styling advice

### 4. Agentic AI Workflow

Four specialized agents work together:

- **Agent 1**: Intent Understanding (extract filters)
- **Agent 2**: Product Retrieval (semantic search)
- **Agent 3**: Styling Advisor (fashion tips)
- **Agent 4**: Outfit Composer (complete looks)

---

##  How to Use

### Basic Search
1. Type: *"casual blue shirt for office"*
2. Click Search
3. Browse results with match scores

### AI-Powered Features
1. Enable **"Use AI Styling Advice"**
2. Search for items
3. Get personalized tips + product images

### Color-Specific Search
- *"black dress"* → Only black dresses
- If no exact match → Shows alternatives with message

### View Details
- Click **"👀 View Details"**
- See full info + outfit suggestions

---

##  Performance

- **Products**: ~4,500
- **Search Speed**: <50ms
- **First Load**: 3-5 seconds
- **Subsequent**: <1 second (cached)
- **Memory**: ~500MB

---

## 🗂️ Project Structure

```
smart-wardrobe/
├── .streamlit/
│   └── config.toml       # Performance config
├── app.py               # Main Streamlit app
├── endee_db.py         # Vector database
├── semantic_search.py   # Search engine
├── rag_agent.py        # AI agents
├── data_processor.py    # Data pipeline
├── requirements.txt     # Dependencies
├── .env.example        # Config template
└── README.md           # This file
```

---

## 🔧 API Usage

### Endee Database
```python
db = EndeeDB("database")

# Insert
db.insert([{'id': '1', 'name': 'Shirt', 'embedding': [...]}])

# Search
results = db.search(query_embedding, filters={'gender': 'Men'}, top_k=20)

# Stats
stats = db.get_stats()
```

### Semantic Search
```python
search = SemanticSearch()
results = search.search("blue shirt", top_k=20)
outfits = search.get_outfit_suggestions(product_id='1')
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "Database not found" | Run `python data_processor.py` |
| "GROQ_API_KEY not set" | Create `.env` with API key |
| Slow loading | First load downloads model (3-5s), then cached |
| Images not showing | Some URLs may be broken (expected) |

---

## 📄 License

MIT License - See [LICENSE](LICENSE)

---

##  Acknowledgments

- **Dataset**: [Zara Dataset](https://www.kaggle.com/datasets/abhinavtyagi2708/zara-dataset-men-and-women-clothing)
- **Embeddings**: [Sentence Transformers](https://www.sbert.net/)
- **Vector Search**: [FAISS](https://github.com/facebookresearch/faiss)
- **LLM**: [Groq AI](https://groq.com/)
- **UI**: [Streamlit](https://streamlit.io/)

---

##  Future Enhancements

- [ ] Image-based search
- [ ] User accounts & saved wardrobes
- [ ] Weather-based recommendations
- [ ] Mobile app
- [ ] Multi-language support

---

**Built with  using Endee, Semantic Search, RAG, and Agentic AI**

 **Star this repo if you find it helpful!**