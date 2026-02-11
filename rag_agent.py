"""
RAG Agent - Retrieval Augmented Generation with Agentic AI Workflow
Uses Groq API for fast, free LLM inference
"""
import os
from groq import Groq
from typing import List, Dict
from semantic_search import SemanticSearch

class RAGAgent:
    def __init__(self, api_key: str = None):
        """Initialize RAG agent with Groq API"""
        self.api_key = api_key or os.getenv('GROQ_API_KEY')
        
        if not self.api_key:
            print("⚠️  Warning: GROQ_API_KEY not set. AI features will be limited.")
            self.client = None
        else:
            self.client = Groq(api_key=self.api_key)
        
        self.search_engine = SemanticSearch()
    
    def extract_search_intent(self, user_query: str) -> Dict:
        """
        Agent 1: Intent Understanding
        Extract filters and search intent from user query
        """
        # Extract color keywords
        colors = {
            'black': ['black', 'noir'],
            'white': ['white', 'ivory', 'cream'],
            'blue': ['blue', 'navy', 'azure', 'cobalt'],
            'red': ['red', 'crimson', 'burgundy', 'maroon'],
            'green': ['green', 'olive', 'emerald'],
            'yellow': ['yellow', 'gold', 'mustard'],
            'pink': ['pink', 'rose', 'magenta'],
            'purple': ['purple', 'violet', 'lavender'],
            'brown': ['brown', 'tan', 'beige', 'khaki'],
            'grey': ['grey', 'gray', 'silver'],
            'orange': ['orange', 'coral']
        }
        
        detected_color = None
        query_lower = user_query.lower()
        
        for color, keywords in colors.items():
            if any(keyword in query_lower for keyword in keywords):
                detected_color = color
                break
        
        if not self.client:
            # Fallback: basic keyword extraction
            filters = {}
            if 'men' in user_query.lower():
                filters['gender'] = 'Men'
            elif 'women' in user_query.lower():
                filters['gender'] = 'Women'
            
            return {
                'query': user_query,
                'filters': filters,
                'color': detected_color,
                'color_strict': detected_color is not None
            }
        
        try:
            prompt = f"""You are a fashion search assistant. Analyze this search query and extract:
1. Main search intent (what they're looking for)
2. Gender preference (Men/Women/None)
3. Category preference (Tops/Bottoms/Dresses/Shoes/Accessories/None)
4. Style keywords

User query: "{user_query}"

Respond in this exact format:
INTENT: <main search intent>
GENDER: <Men/Women/None>
CATEGORY: <Tops/Bottoms/Dresses/Shoes/Accessories/None>
KEYWORDS: <comma-separated style keywords>
"""
            
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=200
            )
            
            result = response.choices[0].message.content
            
            # Parse response
            intent = {}
            filters = {}
            
            for line in result.split('\n'):
                if line.startswith('INTENT:'):
                    intent['query'] = line.replace('INTENT:', '').strip()
                elif line.startswith('GENDER:'):
                    gender = line.replace('GENDER:', '').strip()
                    if gender in ['Men', 'Women']:
                        filters['gender'] = gender
                elif line.startswith('CATEGORY:'):
                    category = line.replace('CATEGORY:', '').strip()
                    if category in ['Tops', 'Bottoms', 'Dresses', 'Shoes', 'Accessories']:
                        filters['main_category'] = category
                elif line.startswith('KEYWORDS:'):
                    intent['keywords'] = line.replace('KEYWORDS:', '').strip()
            
            intent['filters'] = filters
            intent['color'] = detected_color
            intent['color_strict'] = detected_color is not None
            
            if 'query' not in intent:
                intent['query'] = user_query
            
            return intent
            
        except Exception as e:
            print(f"Error in intent extraction: {e}")
            return {
                'query': user_query,
                'filters': {},
                'color': detected_color,
                'color_strict': detected_color is not None
            }
    
    def retrieve_products(self, intent: Dict, top_k: int = 10) -> Dict:
        """
        Agent 2: Product Retrieval with color filtering
        Search for products using semantic search
        """
        query = intent.get('query', '')
        filters = intent.get('filters', {})
        color = intent.get('color')
        color_strict = intent.get('color_strict', False)
        
        # First search - get more results for color filtering
        search_k = top_k * 3 if color else top_k
        results = self.search_engine.search(query, filters=filters, top_k=search_k)
        
        # Filter by color if specified
        if color and color_strict:
            exact_matches = []
            fallback_matches = []
            
            for product in results:
                product_text = f"{product.get('name', '')} {product.get('description', '')}".lower()
                
                # Check if color is mentioned in product
                if color in product_text:
                    exact_matches.append(product)
                else:
                    fallback_matches.append(product)
            
            return {
                'exact': exact_matches[:top_k],
                'fallback': fallback_matches[:top_k],
                'color_requested': color,
                'has_exact_matches': len(exact_matches) > 0
            }
        
        return {
            'exact': results[:top_k],
            'fallback': [],
            'color_requested': None,
            'has_exact_matches': True
        }
    
    def generate_styling_advice(self, user_query: str, products: List[Dict]) -> str:
        """
        Agent 3: Styling Advisor
        Generate personalized styling tips based on retrieved products
        """
        if not self.client or not products:
            return "Here are some products that match your search!"
        
        try:
            # Prepare product context with more details
            product_context = ""
            for i, p in enumerate(products[:3], 1):
                product_context += f"{i}. {p['name']} - ₹{p['price']:.0f} - {p.get('main_category', '')}\n"
            
            prompt = f"""You are a professional fashion stylist. A customer asked: "{user_query}"

Top matching products:
{product_context}

Provide styling advice in 2-3 sentences that:
1. Highlights why these specific products are great choices
2. Mentions specific product names when relevant
3. Gives one quick styling tip

Keep it under 80 words, friendly and helpful.
"""
            
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=150
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"Error in styling advice: {e}")
            return "Here are some great options for you!"
    
    def generate_outfit_recommendations(self, product: Dict) -> str:
        """
        Agent 4: Outfit Composer
        Generate complete outfit suggestions
        """
        if not self.client:
            return f"Complete your look with complementary items!"
        
        try:
            outfit_items = self.search_engine.get_outfit_suggestions(product['id'])
            
            # Prepare context
            context = f"Base item: {product['name']} ({product['main_category']})\n\n"
            context += "Suggested pairings:\n"
            
            for category, items in outfit_items.items():
                if items:
                    context += f"{category}: {items[0]['name']}\n"
            
            prompt = f"""You are a fashion stylist creating a complete outfit.

{context}

Create a brief outfit description (2-3 sentences) explaining how these pieces work together. Be enthusiastic and stylish!
"""
            
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.8,
                max_tokens=100
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"Error in outfit recommendation: {e}")
            return "These items will look great together!"
    
    def agentic_search(self, user_query: str, top_k: int = 10) -> Dict:
        """
        Complete Agentic AI Workflow with color filtering
        1. Understand intent
        2. Retrieve products  
        3. Generate styling advice
        4. Return comprehensive results
        """
        # Agent 1: Intent Understanding
        intent = self.extract_search_intent(user_query)
        print(f"🤖 Intent: {intent}")
        
        # Agent 2: Product Retrieval with color filtering
        retrieval_result = self.retrieve_products(intent, top_k=top_k)
        
        exact_matches = retrieval_result['exact']
        fallback_matches = retrieval_result['fallback']
        color_requested = retrieval_result['color_requested']
        has_exact = retrieval_result['has_exact_matches']
        
        print(f"🔍 Found {len(exact_matches)} exact matches")
        if fallback_matches:
            print(f"🔍 Found {len(fallback_matches)} fallback matches")
        
        # Agent 3: Styling Advice
        products_for_advice = exact_matches if exact_matches else fallback_matches
        styling_advice = self.generate_styling_advice(user_query, products_for_advice)
        
        return {
            'intent': intent,
            'products': exact_matches,
            'fallback_products': fallback_matches,
            'styling_advice': styling_advice,
            'total_results': len(exact_matches),
            'color_requested': color_requested,
            'has_exact_matches': has_exact,
            'show_fallback_message': color_requested and not has_exact
        }

if __name__ == "__main__":
    # Test RAG agent
    from dotenv import load_dotenv
    load_dotenv()
    
    agent = RAGAgent()
    
    # Test search
    results = agent.agentic_search("casual shirt for summer")
    
    print("\n📝 Styling Advice:")
    print(results['styling_advice'])
    print(f"\n🛍️ Found {results['total_results']} products")