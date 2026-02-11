"""
Semantic Search - Vector similarity search using Endee database
"""
import numpy as np
from sentence_transformers import SentenceTransformer
from endee_db import EndeeDB
from typing import List, Dict

class SemanticSearch:
    def __init__(self, db_path="database"):
        """Initialize semantic search with Endee database"""
        self.db = EndeeDB(db_path)
        
        # Load same model used for embedding (suppress output)
        import warnings
        warnings.filterwarnings('ignore')
        
        self.model = SentenceTransformer('all-MiniLM-L6-v2', device='cpu')
        self.model.max_seq_length = 128  # Reduce max length for faster encoding
        
    def cosine_similarity(self, vec1, vec2):
        """Calculate cosine similarity between two vectors"""
        vec1 = np.array(vec1)
        vec2 = np.array(vec2)
        return np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
    
    def search(self, query: str, filters: Dict = None, top_k: int = 20) -> List[Dict]:
        """
        Semantic search for products using Endee vector database
        
        Args:
            query: Search query text
            filters: Dictionary of filters (gender, main_category, price_range)
            top_k: Number of results to return
        
        Returns:
            List of products sorted by relevance
        """
        # Generate query embedding
        query_embedding = self.model.encode(query).tolist()
        
        # Search in Endee database
        results = self.db.search(
            query_embedding=query_embedding,
            filters=filters,
            top_k=top_k
        )
        
        return results
    
    def get_recommendations(self, product_id: str, top_k: int = 5) -> List[Dict]:
        """Get similar products based on a product ID using Endee"""
        product = self.db.get_by_id(product_id)
        
        if not product or not product.get('embedding'):
            return []
        
        # Use Endee to find similar products
        results = self.db.search(
            query_embedding=product['embedding'],
            filters=None,
            top_k=top_k + 1  # +1 because it will include itself
        )
        
        # Remove the product itself from results
        results = [r for r in results if r['id'] != product_id][:top_k]
        
        return results
    
    def get_outfit_suggestions(self, product_id: str, top_k: int = 3) -> Dict:
        """
        Get complete outfit suggestions using Endee
        Returns complementary items (if top, suggest bottoms, etc.)
        """
        product = self.db.get_by_id(product_id)
        
        if not product:
            return {}
        
        main_category = product.get('main_category')
        product_embedding = product.get('embedding', [])
        
        if not product_embedding:
            return {}
        
        # Define complementary categories
        complements = {
            'Tops': ['Bottoms', 'Shoes'],
            'Bottoms': ['Tops', 'Shoes'],
            'Dresses': ['Shoes', 'Accessories'],
            'Shoes': ['Tops', 'Bottoms']
        }
        
        suggestions = {}
        complement_categories = complements.get(main_category, [])
        
        for comp_category in complement_categories:
            # Search for items in complementary category using Endee
            results = self.db.search(
                query_embedding=product_embedding,
                filters={'main_category': comp_category},
                top_k=top_k
            )
            
            suggestions[comp_category] = results
        
        return suggestions

if __name__ == "__main__":
    # Test semantic search
    search_engine = SemanticSearch()
    
    # Test query
    results = search_engine.search("casual blue shirt", top_k=5)
    
    print(f"Found {len(results)} results:")
    for i, product in enumerate(results, 1):
        print(f"{i}. {product['name']} (Score: {product['similarity_score']:.3f})")