"""
Endee Database Implementation using FAISS
Vector database for storing and searching product embeddings
Compatible with Python 3.14+
"""
import faiss
import numpy as np
import json
import pickle
from pathlib import Path
from typing import List, Dict, Optional

class EndeeDB:
    """
    Endee - Vector Database Implementation using FAISS
    Fast and efficient similarity search
    """
    
    def __init__(self, db_path: str = "database"):
        """
        Initialize Endee database
        
        Args:
            db_path: Path to store the database
        """
        self.db_path = Path(db_path)
        self.db_path.mkdir(exist_ok=True)
        
        self.index_path = self.db_path / "endee_index.faiss"
        self.metadata_path = self.db_path / "endee_metadata.pkl"
        
        # Load existing database or create new (silent loading)
        if self.index_path.exists() and self.metadata_path.exists():
            self._load()
        else:
            self.index = None
            self.products = []
            self.dimension = 384  # Sentence transformer dimension
    
    def _load(self):
        """Load database from disk"""
        # Load FAISS index
        self.index = faiss.read_index(str(self.index_path))
        self.dimension = self.index.d
        
        # Load metadata
        with open(self.metadata_path, 'rb') as f:
            self.products = pickle.load(f)
    
    def _save(self):
        """Save database to disk"""
        if self.index is not None:
            faiss.write_index(self.index, str(self.index_path))
        
        with open(self.metadata_path, 'wb') as f:
            pickle.dump(self.products, f)
    
    def insert(self, products: List[Dict]) -> int:
        """
        Insert products into Endee database
        
        Args:
            products: List of product dictionaries with embeddings
            
        Returns:
            Number of products inserted
        """
        if not products:
            return 0
        
        # Extract embeddings
        embeddings = np.array([p['embedding'] for p in products], dtype='float32')
        
        # Create or update FAISS index
        if self.index is None:
            self.dimension = embeddings.shape[1]
            # Use IndexFlatIP for cosine similarity (after normalization)
            self.index = faiss.IndexFlatIP(self.dimension)
            
            # Normalize vectors for cosine similarity
            faiss.normalize_L2(embeddings)
            self.index.add(embeddings)
            self.products = products
        else:
            # Normalize and add to existing index
            faiss.normalize_L2(embeddings)
            self.index.add(embeddings)
            self.products.extend(products)
        
        # Save to disk
        self._save()
        
        return len(products)
    
    def search(self, 
               query_embedding: List[float], 
               filters: Optional[Dict] = None, 
               top_k: int = 20) -> List[Dict]:
        """
        Search for similar products using vector similarity
        
        Args:
            query_embedding: Query vector
            filters: Optional filters (gender, main_category, price_range)
            top_k: Number of results to return
            
        Returns:
            List of products with similarity scores
        """
        if self.index is None or len(self.products) == 0:
            return []
        
        # Convert query to numpy array and normalize
        query_vec = np.array([query_embedding], dtype='float32')
        faiss.normalize_L2(query_vec)
        
        # Search in FAISS (get more results to account for filtering)
        search_k = min(top_k * 5, len(self.products))
        distances, indices = self.index.search(query_vec, search_k)
        
        # Convert results to products
        results = []
        for i, idx in enumerate(indices[0]):
            if idx == -1:  # FAISS returns -1 for invalid indices
                continue
            
            product = self.products[idx].copy()
            
            # Apply filters
            if filters:
                # Gender filter
                if filters.get('gender') and product.get('gender') != filters['gender']:
                    continue
                
                # Category filter
                if filters.get('main_category') and product.get('main_category') != filters['main_category']:
                    continue
                
                # Price filters
                price = product.get('price', 0)
                if filters.get('price_min') and price < filters['price_min']:
                    continue
                if filters.get('price_max') and price > filters['price_max']:
                    continue
            
            # Add similarity score (FAISS returns inner product after normalization = cosine similarity)
            product['similarity_score'] = float(distances[0][i])
            results.append(product)
            
            if len(results) >= top_k:
                break
        
        return results
    
    def get_by_id(self, product_id: str) -> Optional[Dict]:
        """
        Get a product by ID
        
        Args:
            product_id: Product ID
            
        Returns:
            Product dict or None
        """
        for product in self.products:
            if product.get('id') == product_id:
                return product.copy()
        return None
    
    def get_all(self) -> List[Dict]:
        """
        Get all products from database
        
        Returns:
            List of all products
        """
        return [p.copy() for p in self.products]
    
    def count(self) -> int:
        """Get total number of products"""
        return len(self.products)
    
    def clear(self):
        """Clear all data from database"""
        self.index = None
        self.products = []
        
        # Delete files
        if self.index_path.exists():
            self.index_path.unlink()
        if self.metadata_path.exists():
            self.metadata_path.unlink()
        
        print("✅ Database cleared")
    
    def get_stats(self) -> Dict:
        """
        Get database statistics
        
        Returns:
            Dictionary with statistics
        """
        # Count by category
        categories = {}
        for product in self.products:
            cat = product.get('main_category', 'Others')
            categories[cat] = categories.get(cat, 0) + 1
        
        # Count by gender
        genders = {}
        for product in self.products:
            gender = product.get('gender', 'Unknown')
            genders[gender] = genders.get(gender, 0) + 1
        
        return {
            'total': len(self.products),
            'categories': categories,
            'genders': genders
        }

if __name__ == "__main__":
    # Test Endee database
    db = EndeeDB()
    print(f"Endee database initialized with {db.count()} products")
    
    if db.count() > 0:
        stats = db.get_stats()
        print(f"\n📊 Statistics:")
        print(f"Total: {stats['total']}")
        print(f"Categories: {stats['categories']}")
        print(f"Genders: {stats['genders']}")