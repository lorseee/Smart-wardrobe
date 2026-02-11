"""
Smart Wardrobe App - AI-Powered Fashion Search
Semantic Search + RAG + Agentic AI Workflow
"""
import streamlit as st
import os
from pathlib import Path
from semantic_search import SemanticSearch
from rag_agent import RAGAgent
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page config
st.set_page_config(
    page_title="Smart Wardrobe - AI Fashion Search",
    page_icon="👔",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Suppress warnings for faster loading
import warnings
warnings.filterwarnings('ignore')
import logging
logging.getLogger().setLevel(logging.ERROR)

# Optimize Streamlit
import os
os.environ['TOKENIZERS_PARALLELISM'] = 'false'  # Avoid tokenizer warnings

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 1rem;
    }
    .sub-header {
        text-align: center;
        color: #666;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }
    .product-card {
        border: 1px solid #ddd;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
        transition: transform 0.2s;
    }
    .product-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    .advice-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 10px;
        margin: 20px 0;
    }
    .stButton>button {
        width: 100%;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 10px;
        border-radius: 5px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'search_results' not in st.session_state:
    st.session_state.search_results = None
if 'selected_product' not in st.session_state:
    st.session_state.selected_product = None

# Initialize components
@st.cache_resource
def load_search_engine():
    """Load semantic search engine - cached for performance"""
    if not Path("database").exists():
        st.error("❌ Endee database not found! Please run data_processor.py first.")
        st.stop()
    
    import warnings
    warnings.filterwarnings('ignore')
    
    return SemanticSearch()

@st.cache_resource
def load_rag_agent():
    """Load RAG agent - cached for performance"""
    import warnings
    warnings.filterwarnings('ignore')
    
    return RAGAgent()

# Show loading spinner
with st.spinner("🚀 Loading Smart Wardrobe..."):
    # Load components (only happens once due to caching)
    search_engine = load_search_engine()
    rag_agent = load_rag_agent()

# Header
st.markdown('<h1 class="main-header">👔 Smart Wardrobe</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">AI-Powered Fashion Search with Semantic Understanding</p>', unsafe_allow_html=True)

# Sidebar - AI Features only
with st.sidebar:
    st.markdown("### 🤖 AI Features")
    use_ai = st.checkbox("Use AI Styling Advice", value=True)
    
    st.markdown("---")
    st.markdown("### 💡 How to Use")
    st.markdown("""
    1. **Search** for items using natural language
    2. **Enable AI** for styling advice
    3. **Click products** to see outfit suggestions
    4. **Enjoy** your personalized wardrobe!
    """)

# Main search area
# Check if there's an example query to use
default_query = st.session_state.get('example_query', '')
if default_query:
    # Clear the example query after using it
    st.session_state.example_query = None

search_query = st.text_input(
    "🔍 What are you looking for?",
    value=default_query,
    placeholder="e.g., casual blue shirt for summer, formal black dress, comfortable sneakers...",
    key="search_input"
)

col1, col2 = st.columns([3, 1])
with col1:
    search_button = st.button("🔍 Search", use_container_width=True)
with col2:
    clear_button = st.button("🔄 Clear", use_container_width=True)

if clear_button:
    st.session_state.search_results = None
    st.session_state.selected_product = None
    st.rerun()

# Perform search
if search_button and search_query:
    with st.spinner("🔍 Searching for the perfect items..."):
        # No filters - search everything
        filters = {}
        
        # Use agentic AI workflow if enabled
        if use_ai and os.getenv('GROQ_API_KEY'):
            results = rag_agent.agentic_search(search_query, top_k=20)
            st.session_state.search_results = results['products']
            st.session_state.fallback_results = results.get('fallback_products', [])
            st.session_state.show_fallback = results.get('show_fallback_message', False)
            st.session_state.color_requested = results.get('color_requested')
            
            # Display AI styling advice
            st.markdown('<div class="advice-box">', unsafe_allow_html=True)
            st.markdown("### 💡 AI Styling Advice")
            st.write(results['styling_advice'])
            
            # Show top 3 recommended products with images
            if results['products']:
                st.markdown("#### 🌟 Top Recommendations:")
                cols = st.columns(3)
                for idx, product in enumerate(results['products'][:3]):
                    with cols[idx]:
                        if product.get('image_url'):
                            try:
                                st.image(product['image_url'], use_container_width=True)
                            except:
                                pass
                        st.markdown(f"**{product['name'][:50]}**")
                        st.markdown(f"₹{product['price']:.0f}")
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Show color filtering message
            if results.get('color_requested') and not results.get('has_exact_matches'):
                st.warning(f"⚠️ No exact matches for '{results['color_requested']}' color found. Showing similar alternatives that might fit your style!")
        else:
            # Standard semantic search
            products = search_engine.search(search_query, filters=filters, top_k=20)
            st.session_state.search_results = products
            st.session_state.fallback_results = []
            st.session_state.show_fallback = False

# Display results
if st.session_state.search_results:
    st.markdown(f"### 🛍️ Found {len(st.session_state.search_results)} Products")
    
    # Display in grid (3 columns)
    results = st.session_state.search_results
    
    for i in range(0, len(results), 3):
        cols = st.columns(3)
        
        for j, col in enumerate(cols):
            if i + j < len(results):
                product = results[i + j]
                
                with col:
                    # Create a card-like container
                    with st.container():
                        # Product image - only show if exists
                        if product.get('image_url'):
                            try:
                                st.image(product['image_url'], use_container_width=True)
                            except:
                                pass  # Skip broken images
                        
                        # Product details in a compact card format
                        st.markdown(f"""
                        <div style="
                            background: linear-gradient(135deg, #667eea22 0%, #764ba222 100%);
                            padding: 15px;
                            border-radius: 10px;
                            border-left: 4px solid #667eea;
                            margin: 10px 0;
                        ">
                            <h4 style="margin: 0 0 10px 0; color: #667eea;">{product['name'][:80]}</h4>
                            <p style="margin: 5px 0; font-size: 1.1em;"><strong>💰 ₹{product['price']:.2f}</strong></p>
                            <p style="margin: 5px 0;">📁 {product.get('main_category', 'N/A')}</p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Similarity score
                        if 'similarity_score' in product:
                            st.progress(float(product['similarity_score']))
                            st.caption(f"Match: {product['similarity_score']*100:.1f}%")
                        
                        # View details button
                        if st.button(f"👀 View Details", key=f"view_{product['id']}", use_container_width=True):
                            st.session_state.selected_product = product
                        
                        # Product link
                        if product.get('link'):
                            st.markdown(f"[🔗 View on Zara]({product['link']})")
                        
                        st.markdown("---")

# Show fallback products if color wasn't found
if st.session_state.get('show_fallback') and st.session_state.get('fallback_results'):
    color = st.session_state.get('color_requested', 'requested color')
    st.markdown(f"### 💡 No exact '{color}' matches, but these might work for you:")
    
    fallback = st.session_state.fallback_results[:9]  # Show max 9 fallback items
    
    for i in range(0, len(fallback), 3):
        cols = st.columns(3)
        
        for j, col in enumerate(cols):
            if i + j < len(fallback):
                product = fallback[i + j]
                
                with col:
                    with st.container():
                        if product.get('image_url'):
                            try:
                                st.image(product['image_url'], use_container_width=True)
                            except:
                                pass
                        
                        # Compact card
                        st.markdown(f"""
                        <div style="
                            background: linear-gradient(135deg, #ffa50022 0%, #ff634722 100%);
                            padding: 15px;
                            border-radius: 10px;
                            border-left: 4px solid #ffa500;
                            margin: 10px 0;
                        ">
                            <h4 style="margin: 0 0 10px 0; color: #ff6347;">{product['name'][:80]}</h4>
                            <p style="margin: 5px 0; font-size: 1.1em;"><strong>💰 ₹{product['price']:.2f}</strong></p>
                            <p style="margin: 5px 0;">📁 {product.get('main_category', 'N/A')}</p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        if st.button(f"👀 View", key=f"view_fb_{product['id']}", use_container_width=True):
                            st.session_state.selected_product = product
                        
                        if product.get('link'):
                            st.markdown(f"[🔗 View on Zara]({product['link']})")
                        
                        st.markdown("---")

# Product detail modal
if st.session_state.selected_product:
    product = st.session_state.selected_product
    
    st.markdown("---")
    st.markdown("## 📋 Product Details")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        if product.get('image_url'):
            try:
                st.image(product['image_url'], use_container_width=True)
            except:
                pass  # Skip broken images
    
    with col2:
        st.markdown(f"### {product['name']}")
        st.markdown(f"**Price:** ₹{product['price']:.2f}")
        st.markdown(f"**Category:** {product.get('main_category', 'N/A')}")
        st.markdown(f"**Gender:** {product.get('gender', 'N/A')}")
        st.markdown(f"**Description:**")
        st.write(product.get('description', 'No description available'))
        
        if product.get('link'):
            st.markdown(f"[🛒 Buy on Zara]({product['link']})")
    
    # Get outfit suggestions
    st.markdown("### 👔 Complete the Look")
    
    with st.spinner("Generating outfit suggestions..."):
        outfit_items = search_engine.get_outfit_suggestions(product['id'], top_k=3)
        
        if outfit_items:
            # Generate AI recommendation
            if use_ai and os.getenv('GROQ_API_KEY'):
                outfit_advice = rag_agent.generate_outfit_recommendations(product)
                st.info(outfit_advice)
            
            for category, items in outfit_items.items():
                if items:
                    st.markdown(f"#### {category}")
                    cols = st.columns(min(len(items), 3))
                    
                    for idx, item in enumerate(items[:3]):
                        with cols[idx]:
                            if item.get('image_url'):
                                try:
                                    st.image(item['image_url'], use_container_width=True)
                                except:
                                    pass  # Skip broken images
                            
                            st.markdown(f"**{item['name'][:40]}**")
                            st.markdown(f"₹{item['price']:.2f}")
                            if item.get('link'):
                                st.markdown(f"[View]({item['link']})")
    
    if st.button("✖️ Close Details"):
        st.session_state.selected_product = None
        st.rerun()

# Welcome message (when no search)
if not st.session_state.search_results and not search_query:
    st.markdown("---")
    st.markdown("### 🌟 Welcome to Smart Wardrobe!")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("#### 🔍 Semantic Search")
        st.write("Search using natural language. Try 'comfortable summer dress' or 'formal black shoes'")
    
    with col2:
        st.markdown("#### 🤖 AI Powered")
        st.write("Get personalized styling advice and outfit recommendations powered by AI")
    
    with col3:
        st.markdown("#### 👔 Smart Outfits")
        st.write("Discover complete outfit combinations that work perfectly together")

# About Us Section
st.markdown("---")
st.markdown("## 📖 About Smart Wardrobe")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 🎯 Our Mission")
    st.write("""
    Smart Wardrobe uses cutting-edge AI to help you discover and style 
    clothing items effortlessly. We combine semantic search, RAG, and 
    agentic AI workflows to create a personalized shopping experience.
    """)

with col2:
    st.markdown("### 🛠️ Technologies")
    st.write("""
    - **Endee Database**: Vector storage for fast similarity search
    - **Semantic Search**: Understand natural language queries
    - **RAG (Retrieval Augmented Generation)**: Context-aware AI responses
    - **Agentic AI**: 4 specialized agents working together
    """)

with col3:
    st.markdown("### ✨ Features")
    st.write("""
    - Natural language product search
    - AI-powered styling advice
    - Complete outfit recommendations
    - Smart product categorization
    - Real-time search results
    """)

st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666; padding: 20px;'>
        <p style='font-size: 0.9rem;'>Built with ❤️ using Streamlit, Endee, Sentence Transformers & Groq AI</p>
        <p style='font-size: 0.8rem;'>Semantic Search • RAG • Agentic AI Workflow</p>
        <p style='font-size: 0.8rem;'>© 2026 Smart Wardrobe. All rights reserved.</p>
    </div>
    """,
    unsafe_allow_html=True
)