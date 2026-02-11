# 🔄 Smart Wardrobe - Visual Workflows

## User Journey Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER OPENS APP                          │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      LANDING PAGE                               │
│  • Welcome message                                              │
│  • Search bar                                                   │
│  • Example queries                                              │
│  • Feature highlights                                           │
└────────────────────────────┬────────────────────────────────────┘
                             │
                    User enters query
                             │
                             ▼
        ┌────────────────────┴────────────────────┐
        │                                         │
    AI Enabled?                              AI Disabled?
        │                                         │
        ▼                                         ▼
┌──────────────────┐                    ┌──────────────────┐
│  AGENTIC SEARCH  │                    │  SIMPLE SEARCH   │
│  (4 Agents)      │                    │  (Vector Only)   │
└────────┬─────────┘                    └────────┬─────────┘
         │                                       │
         └───────────────┬───────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      SEARCH RESULTS                             │
│  • Grid of products (3 columns)                                 │
│  • Similarity scores                                            │
│  • Filters applied                                              │
│  • AI styling advice (if enabled)                               │
└────────────────────────────┬────────────────────────────────────┘
                             │
                 User clicks "View Details"
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    PRODUCT DETAIL PAGE                          │
│  • Large image                                                  │
│  • Full description                                             │
│  • Price, category, gender                                      │
│  • "Complete the Look" section                                  │
│    - Complementary items                                        │
│    - AI outfit composition (if enabled)                         │
└────────────────────────────┬────────────────────────────────────┘
                             │
                 User can click product links
                             │
                             ▼
                    Opens Zara website
```

## Data Processing Workflow

```
START: User runs `python data_processor.py`
│
├─ Step 1: Load CSV Files
│  ├─ Scan data/Men/Men/*.csv
│  ├─ Scan data/Women/Women/*.csv
│  └─ Found ~43 CSV files
│
├─ Step 2: For Each CSV File
│  ├─ Read with pandas
│  ├─ Parse each row:
│  │  ├─ Clean product name
│  │  ├─ Extract image URL from JSON string
│  │  ├─ Parse price (remove ₹, commas)
│  │  ├─ Get description
│  │  └─ Get product link
│  │
│  ├─ Categorize product:
│  │  ├─ Check keywords in category name
│  │  └─ Assign to: Tops/Bottoms/Dresses/Shoes/Accessories/Others
│  │
│  ├─ Generate embedding:
│  │  ├─ Combine: name + description
│  │  ├─ Pass to Sentence Transformer
│  │  └─ Get 384-dim vector
│  │
│  └─ Create product object
│
├─ Step 3: Bulk Insert to Database
│  ├─ All products → database/endee.json
│  └─ Structure: {id, name, desc, price, category, embedding, ...}
│
└─ Step 4: Show Statistics
   ├─ Total products: 4,523
   ├─ By category: Tops: 1,234, Bottoms: 567, ...
   └─ By gender: Men: 2,150, Women: 2,373

COMPLETE: Database ready for searches!
```

## Semantic Search Workflow

```
User Query: "casual blue shirt for summer"
│
├─ Step 1: Encode Query
│  ├─ Input: "casual blue shirt for summer"
│  ├─ Model: all-MiniLM-L6-v2
│  └─ Output: [0.123, -0.456, 0.789, ...]  (384 dimensions)
│
├─ Step 2: Get All Products from Database
│  └─ Load from database/endee.json
│
├─ Step 3: Apply Filters (if any)
│  ├─ Gender: Men/Women/All
│  ├─ Category: Tops/Bottoms/etc.
│  └─ Price Range: min-max
│
├─ Step 4: Calculate Similarity for Each Product
│  ├─ For product in filtered_products:
│  │  ├─ Get product embedding
│  │  ├─ Cosine similarity = dot(query, product) / (||query|| * ||product||)
│  │  └─ Score range: 0.0 to 1.0
│  │
│  └─ Example scores:
│     ├─ "Casual Blue Shirt": 0.87
│     ├─ "Summer Cotton Shirt": 0.82
│     ├─ "Formal White Shirt": 0.45
│     └─ "Winter Jacket": 0.12
│
├─ Step 5: Sort by Similarity Score
│  └─ Highest scores first
│
├─ Step 6: Return Top-K Results
│  └─ Default: Top 20 products
│
└─ OUTPUT: List of products with scores

Display to user!
```

## Agentic AI Workflow (Detailed)

```
User Query: "I need something casual for a beach party"
│
├─ AGENT 1: Intent Understanding
│  │
│  ├─ Input to Groq LLM:
│  │  "Analyze this query: 'I need something casual for a beach party'"
│  │  "Extract: Gender, Category, Keywords, Occasion"
│  │
│  ├─ LLM Processing:
│  │  ├─ Understanding context
│  │  ├─ Identifying key attributes
│  │  └─ Structuring output
│  │
│  └─ Output:
│     {
│       query: "casual beach party outfit",
│       filters: {
│         category: "Dresses" or "Tops",
│         style: "casual"
│       },
│       keywords: "beach, party, casual, summer",
│       occasion: "beach party"
│     }
│
├─ AGENT 2: Product Retrieval
│  │
│  ├─ Take intent from Agent 1
│  ├─ Call semantic_search() with filters
│  │
│  └─ Output:
│     [
│       {name: "Flowy Summer Dress", score: 0.89, price: 2990, ...},
│       {name: "Beach Maxi Dress", score: 0.85, price: 3490, ...},
│       {name: "Casual Sundress", score: 0.81, price: 2490, ...}
│     ]
│
├─ AGENT 3: Styling Advisor
│  │
│  ├─ Input to Groq LLM:
│  │  "User wants: 'casual beach party outfit'"
│  │  "Available products:"
│  │  "- Flowy Summer Dress (₹2990)"
│  │  "- Beach Maxi Dress (₹3490)"
│  │  "Generate styling advice (2-3 sentences)"
│  │
│  ├─ LLM Processing:
│  │  ├─ Analyzes occasion (beach party)
│  │  ├─ Considers product features
│  │  └─ Creates personalized advice
│  │
│  └─ Output:
│     "Perfect choices for a beach party! The flowy summer dress 
│      will keep you cool and comfortable. Pair with sandals and 
│      a sun hat for a complete beach-ready look. Don't forget 
│      sunscreen!"
│
├─ AGENT 4: Outfit Composer (when user selects a product)
│  │
│  ├─ User clicks: "Flowy Summer Dress"
│  │
│  ├─ Find Complementary Items:
│  │  ├─ Category logic: Dress → Need Shoes + Accessories
│  │  ├─ Semantic search for matching items
│  │  │
│  │  └─ Found:
│  │     ├─ Shoes: [Strappy Sandals, Beach Slides]
│  │     └─ Accessories: [Sun Hat, Beach Bag]
│  │
│  ├─ Input to Groq LLM:
│  │  "Create outfit with:"
│  │  "Base: Flowy Summer Dress"
│  │  "Shoes: Strappy Sandals"
│  │  "Accessories: Sun Hat, Beach Bag"
│  │
│  └─ Output:
│     "Complete your beach party look with these perfectly 
│      coordinated pieces! The strappy sandals add elegance 
│      while staying comfortable on sand. The sun hat and beach 
│      bag are both stylish and practical for a day by the water!"
│
└─ FINAL OUTPUT TO USER:
   ├─ Search results with products
   ├─ AI styling advice
   ├─ Outfit composition
   └─ Complementary item suggestions
```

## Database Query Flow

```
Query: "Find products similar to 'blue shirt'"
│
├─ Convert to Embedding
│  └─ [0.123, -0.456, ...]
│
├─ Load Database
│  ├─ Open: database/endee.json
│  └─ Get: products table
│
├─ For Each Product:
│  ├─ Load product embedding
│  ├─ Calculate: similarity = cosine(query_emb, product_emb)
│  │
│  │  Formula:
│  │  similarity = Σ(A[i] * B[i]) / (√Σ(A[i]²) * √Σ(B[i]²))
│  │
│  └─ Store: {product, similarity_score}
│
├─ Sort by Score
│  └─ Highest → Lowest
│
└─ Return Top-K
   └─ First 20 results
```

## Complete System Data Flow

```
                    ┌──────────────┐
                    │     USER     │
                    └──────┬───────┘
                           │
                    Search Query
                           │
                           ▼
            ┌──────────────────────────┐
            │   STREAMLIT FRONTEND     │
            │      (app.py)            │
            └──────────┬───────────────┘
                       │
         ┌─────────────┴──────────────┐
         │                            │
    Filters Applied           AI Enabled?
         │                            │
         ▼                            ▼
┌────────────────┐         ┌──────────────────┐
│ SEMANTIC       │         │  RAG AGENT       │
│ SEARCH         │◄────────│  (4 Agents)      │
│ (Vector DB)    │         │                  │
└────────┬───────┘         └────────┬─────────┘
         │                          │
         │                          │
         │                   ┌──────▼──────┐
         │                   │  GROQ LLM   │
         │                   │  (Cloud)    │
         │                   └──────┬──────┘
         │                          │
         └──────────┬───────────────┘
                    │
                    ▼
         ┌─────────────────────┐
         │   ENDEE DATABASE    │
         │   (TinyDB/JSON)     │
         │                     │
         │  • Products         │
         │  • Embeddings       │
         │  • Metadata         │
         └─────────────────────┘
                    │
                    ▼
           Return Results
                    │
                    ▼
            ┌──────────────┐
            │   DISPLAY    │
            │   RESULTS    │
            └──────────────┘
```

## Error Handling Flow

```
User Action
│
├─ Invalid Query?
│  └─ Show: "Please enter a search query"
│
├─ Database Not Found?
│  └─ Show: "Please run data_processor.py first"
│
├─ API Key Missing?
│  └─ Show: "AI features disabled. Add GROQ_API_KEY to use AI"
│
├─ API Rate Limit?
│  └─ Show: "Rate limit reached. Try again later or disable AI"
│
├─ Network Error?
│  └─ Show: "Connection failed. Check internet connection"
│
└─ Image Load Error?
   └─ Show: Placeholder image
```

---

**This visual guide helps understand the complete flow of the Smart Wardrobe application!**
