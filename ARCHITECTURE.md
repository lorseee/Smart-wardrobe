# 🏗️ Architecture & Design Document

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     STREAMLIT UI (app.py)                   │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  Search  │  │ Filters  │  │ Results  │  │ Details  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────┬───────────────────────────────────────┘
                      │
         ┌────────────┴────────────┐
         │                         │
         ▼                         ▼
┌─────────────────┐      ┌──────────────────┐
│   RAG Agent     │      │ Semantic Search  │
│ (rag_agent.py)  │      │(semantic_search) │
│                 │      │      .py)        │
│ ┌─────────────┐ │      │                  │
│ │ Agent 1:    │ │      │ Vector Search    │
│ │ Intent      │ │      │ Cosine Similarity│
│ │ Extraction  │ │      │ Top-K Results    │
│ └─────────────┘ │      └──────────────────┘
│ ┌─────────────┐ │               │
│ │ Agent 2:    │─┼───────────────┘
│ │ Product     │ │
│ │ Retrieval   │ │
│ └─────────────┘ │
│ ┌─────────────┐ │      ┌──────────────────┐
│ │ Agent 3:    │─┼─────▶│   Groq LLM API   │
│ │ Styling     │ │      │  (llama-3.1-8b)  │
│ │ Advisor     │ │      └──────────────────┘
│ └─────────────┘ │
│ ┌─────────────┐ │
│ │ Agent 4:    │ │
│ │ Outfit      │ │
│ │ Composer    │ │
│ └─────────────┘ │
└─────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│   ENDEE DATABASE (TinyDB)       │
│   (database/endee.json)         │
│                                 │
│  Products Table:                │
│  ┌───────────────────────────┐ │
│  │ id, name, description     │ │
│  │ price, category, gender   │ │
│  │ image_url, link           │ │
│  │ embedding [384 dims]      │ │
│  └───────────────────────────┘ │
└─────────────────────────────────┘
         ▲
         │
         │
┌─────────────────────────────────┐
│   DATA PROCESSOR                │
│   (data_processor.py)           │
│                                 │
│  ┌────────────────────────────┐│
│  │ CSV Files (Zara Dataset)  ││
│  │ → Parse & Clean           ││
│  │ → Generate Embeddings     ││
│  │ → Store in Database       ││
│  └────────────────────────────┘│
└─────────────────────────────────┘
```

## Data Flow

### 1. Data Processing Flow

```
CSV Files → Data Processor → Sentence Transformer → Embeddings → Endee DB
                                (all-MiniLM-L6-v2)
```

**Steps:**
1. Read CSV files from `data/Men/` and `data/Women/`
2. Clean and normalize data (prices, categories)
3. Extract image URLs from complex JSON strings
4. Generate 384-dimensional embeddings for each product
5. Categorize products (Tops, Bottoms, Dresses, etc.)
6. Store in TinyDB with vector embeddings

### 2. Search Flow (Non-AI)

```
User Query → Embedding → Cosine Similarity Search → Top-K Products → UI
```

**Steps:**
1. User enters search query: "casual blue shirt"
2. Query is converted to 384-dim vector
3. Calculate cosine similarity with all products
4. Apply filters (gender, category, price)
5. Sort by similarity score
6. Return top 20 results

### 3. Agentic AI Search Flow

```
User Query 
   ↓
Agent 1: Intent Understanding
   ↓
[Query Analysis] → Groq LLM → Extract: Gender, Category, Keywords
   ↓
Agent 2: Product Retrieval
   ↓
[Semantic Search] → Endee DB → Retrieve Top Products
   ↓
Agent 3: Styling Advisor
   ↓
[Product Context] → Groq LLM → Generate Styling Advice
   ↓
Agent 4: Outfit Composer (on product details)
   ↓
[Find Complementary Items] → Groq LLM → Outfit Recommendations
   ↓
Display to User
```

## Component Details

### 1. Data Processor (`data_processor.py`)

**Responsibilities:**
- Load CSV files from dataset
- Clean and normalize data
- Generate embeddings using Sentence Transformers
- Categorize products into main categories
- Store in Endee database

**Key Functions:**
```python
clean_price(price_str) → float
extract_image_url(images_str) → str
categorize_product(category_name) → str
process_csv_files(data_dir) → int
get_stats() → dict
```

**Categorization Logic:**
```
SHIRTS, T-SHIRTS, TOPS, BLAZERS → Tops
TROUSERS, JEANS, SHORTS, SKIRTS → Bottoms
DRESSES, JUMPSUITS → Dresses
SHOES → Shoes
BAGS, ACCESSORIES → Accessories
Others → Others
```

### 2. Semantic Search (`semantic_search.py`)

**Responsibilities:**
- Convert text queries to embeddings
- Perform vector similarity search
- Apply filters
- Get product recommendations
- Generate outfit suggestions

**Key Functions:**
```python
search(query, filters, top_k) → List[Product]
cosine_similarity(vec1, vec2) → float
get_recommendations(product_id, top_k) → List[Product]
get_outfit_suggestions(product_id, top_k) → Dict[Category, Products]
```

**Similarity Calculation:**
```python
similarity = dot(query_vec, product_vec) / (norm(query_vec) * norm(product_vec))
```

### 3. RAG Agent (`rag_agent.py`)

**Responsibilities:**
- Implement agentic AI workflow
- Interact with Groq LLM API
- Generate styling advice
- Create outfit recommendations

**Agents:**

**Agent 1: Intent Understanding**
```python
Input: "casual blue shirt for summer"
Process: LLM analyzes query
Output: {
  query: "casual blue shirt summer",
  filters: {gender: "Men", category: "Tops"},
  keywords: "casual, blue, summer"
}
```

**Agent 2: Product Retrieval**
```python
Input: Intent from Agent 1
Process: Semantic search with filters
Output: List of matching products with scores
```

**Agent 3: Styling Advisor**
```python
Input: User query + Retrieved products
Process: LLM generates contextual advice
Output: "Perfect for summer! Pair with light chinos..."
```

**Agent 4: Outfit Composer**
```python
Input: Selected product
Process: Find complementary items + LLM composition
Output: Complete outfit with styling tips
```

### 4. Streamlit UI (`app.py`)

**Pages:**
1. **Landing Page**: Hero section, search bar, example queries
2. **Search Results**: Grid of products with filters
3. **Product Details**: Full info + outfit suggestions

**Features:**
- Real-time search
- Dynamic filtering
- AI toggle
- Product cards with hover effects
- Modal for product details

## Database Schema (Endee/TinyDB)

```json
{
  "products": [
    {
      "id": "Men_SHIRTS_0",
      "name": "PHOTO PRINT SHIRT",
      "description": "Relaxed-fit shirt with collar...",
      "price": 3290.0,
      "link": "https://www.zara.com/...",
      "image_url": "https://static.zara.net/...",
      "gender": "Men",
      "category": "SHIRTS",
      "main_category": "Tops",
      "embedding": [0.123, -0.456, ...],  // 384 dimensions
      "text": "PHOTO PRINT SHIRT Relaxed-fit..."
    }
  ]
}
```

## Embedding Model

**Model**: `sentence-transformers/all-MiniLM-L6-v2`

**Specifications:**
- Dimensions: 384
- Max sequence length: 256 tokens
- Speed: ~3000 sentences/sec
- Model size: ~80MB
- Quality: Good balance of speed and accuracy

**Why this model?**
- Fast inference (important for 24-hour deadline)
- Small size (easy to download and run)
- Good performance on semantic similarity
- Works well for e-commerce search

## LLM (Groq API)

**Model**: `llama-3.1-8b-instant`

**Specifications:**
- Parameters: 8B
- Speed: ~750 tokens/sec (fastest in the world!)
- Context: 8K tokens
- Cost: FREE (14,400 requests/day)

**Why Groq?**
- Incredibly fast inference
- Free tier is generous
- Easy API integration
- High quality responses

## Performance Metrics

**Data Processing:**
- Time: ~5-10 minutes for 3,000-5,000 products
- Memory: ~500MB during processing
- Output size: ~50-100MB database file

**Search Performance:**
- Query time: <100ms
- Top-20 retrieval: <50ms
- Filter application: <10ms
- Total response: <150ms

**AI Features:**
- Intent extraction: ~500ms
- Styling advice: ~1-2 seconds
- Outfit composition: ~1-2 seconds

## Scalability

**Current Capacity:**
- Products: 3,000-5,000
- Concurrent users: 10-20
- Searches per minute: 100+

**To Scale:**
1. Use proper vector database (Pinecone, Weaviate)
2. Add caching layer (Redis)
3. Implement pagination
4. Use async processing
5. Add CDN for images

## Security Considerations

**Implemented:**
- API keys in `.env` (not in repo)
- Input validation on filters
- Safe URL handling

**For Production:**
- Add rate limiting
- Implement authentication
- Use HTTPS
- Add CORS protection
- Sanitize user inputs
- Add logging and monitoring

## Future Enhancements

1. **Multi-modal Search**: Add CLIP for image-based search
2. **User Profiles**: Save preferences and history
3. **Collaborative Filtering**: "Users who liked X also liked Y"
4. **Real-time Updates**: Sync with actual Zara inventory
5. **Mobile App**: React Native version
6. **Social Features**: Share outfits, get votes
7. **Weather Integration**: Context-aware recommendations

## Testing Strategy

**Unit Tests:**
- Data processor functions
- Similarity calculations
- Filter logic

**Integration Tests:**
- End-to-end search flow
- AI agent workflow
- Database operations

**Manual Tests:**
- UI responsiveness
- Search accuracy
- AI response quality
- Performance benchmarks

## Deployment Options

1. **Streamlit Cloud** (Easiest)
   - Push to GitHub
   - Connect to Streamlit Cloud
   - Add secrets (API keys)
   - Deploy!

2. **Heroku**
   - Create `Procfile`
   - Add buildpacks
   - Deploy with Git

3. **Docker**
   - Create `Dockerfile`
   - Build image
   - Deploy to any cloud

4. **AWS/GCP/Azure**
   - Use EC2/Compute Engine/VM
   - Install dependencies
   - Run with systemd

---

**Built with care for the 24-hour challenge! 🚀**
