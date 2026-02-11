"""
Data Processor - Load Zara dataset into Endee database with embeddings
FIXED VERSION - Works with actual CSV column names
"""
import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
from endee_db import EndeeDB
import json
import os
from pathlib import Path
import re

class DataProcessor:
    def __init__(self, db_path="database"):
        """Initialize data processor with Endee database"""
        self.db = EndeeDB(db_path)
        
        # Load embedding model (lightweight and fast)
        print("Loading embedding model...")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        print("Model loaded successfully!")
        
    def clean_price(self, price_str):
        """Extract numeric price from string"""
        if pd.isna(price_str):
            return 0.0
        # Remove currency symbols and commas
        price_clean = re.sub(r'[^\d.]', '', str(price_str))
        try:
            return float(price_clean)
        except:
            return 0.0
    
    def extract_image_url(self, images_str):
        """Extract first image URL from the images column"""
        if pd.isna(images_str):
            return None
        try:
            # Clean up the string
            images_str = str(images_str).strip()
            
            # Try different methods
            # Method 1: Direct URL extraction with regex
            import re
            urls = re.findall(r'https://[^\s\'"]+\.jpg[^\s\'"]*', images_str)
            if urls:
                # Clean URL - remove everything after ? if present
                clean_url = urls[0].split('?')[0] + '?ts=1693224764546'
                return clean_url
            
            # Method 2: Try eval
            images_str_clean = images_str.replace("'", '"')
            images = eval(images_str_clean)
            if images and len(images) > 0:
                first_image = images[0]
                if isinstance(first_image, dict):
                    url = list(first_image.keys())[0]
                    return url
                elif isinstance(first_image, str):
                    return first_image
        except:
            pass
        
        return None
    
    def categorize_product(self, category_name):
        """Categorize products into main categories"""
        category_upper = category_name.upper()
        
        # Tops
        if any(word in category_upper for word in ['SHIRT', 'T-SHIRT', 'TOP', 'BLOUSE', 'SWEATER', 'CARDIGAN', 'HOODIE', 'SWEATSHIRT', 'BLAZER', 'JACKET', 'KNITWEAR', 'POLO', 'OVERSHIRT']):
            return 'Tops'
        # Bottoms
        elif any(word in category_upper for word in ['TROUSER', 'JEAN', 'SHORT', 'SKIRT', 'PANT']):
            return 'Bottoms'
        # Dresses
        elif any(word in category_upper for word in ['DRESS', 'JUMPSUIT', 'PLAYSUIT']):
            return 'Dresses'
        # Shoes
        elif 'SHOE' in category_upper:
            return 'Shoes'
        # Accessories
        elif any(word in category_upper for word in ['BAG', 'ACCESSORI', 'JEWELLERY']):
            return 'Accessories'
        # Others
        else:
            return 'Others'
    
    def process_csv_files(self, data_dir="data"):
        """Process all CSV files and load into database"""
        data_path = Path(data_dir)
        all_products = []
        
        # Process Men's clothing
        men_path = data_path / "Men" / "Men"
        women_path = data_path / "Women" / "Women"
        
        for gender, gender_path in [("Men", men_path), ("Women", women_path)]:
            if not gender_path.exists():
                print(f"Warning: {gender_path} not found")
                continue
                
            csv_files = list(gender_path.glob("*.csv"))
            print(f"\nProcessing {len(csv_files)} categories for {gender}...")
            
            for csv_file in csv_files:
                try:
                    category = csv_file.stem  # Get filename without extension
                    print(f"  Loading {category}...")
                    
                    df = pd.read_csv(csv_file, encoding='utf-8', on_bad_lines='skip')
                    
                    # Handle different column name variations
                    name_col = None
                    for col in df.columns:
                        if 'name' in col.lower() or 'product' in col.lower():
                            name_col = col
                            break
                    
                    desc_col = None
                    for col in df.columns:
                        if 'detail' in col.lower() or 'description' in col.lower():
                            desc_col = col
                            break
                    
                    link_col = None
                    for col in df.columns:
                        if 'link' in col.lower():
                            link_col = col
                            break
                    
                    price_col = None
                    for col in df.columns:
                        if 'price' in col.lower():
                            price_col = col
                            break
                    
                    image_col = None
                    for col in df.columns:
                        if 'image' in col.lower():
                            image_col = col
                            break
                    
                    count = 0
                    for idx, row in df.iterrows():
                        # Extract and clean data
                        product_name = str(row.get(name_col, '') if name_col else '')
                        if not product_name or product_name == 'nan':
                            continue
                            
                        details = str(row.get(desc_col, '') if desc_col else '')
                        link = str(row.get(link_col, '') if link_col else '')
                        price = self.clean_price(row.get(price_col, 0) if price_col else 0)
                        
                        # Extract image URL
                        image_url = None
                        if image_col and not pd.isna(row.get(image_col)):
                            image_url = self.extract_image_url(row.get(image_col))
                        
                        # Create text for embedding (name + details + category for better search)
                        text_for_embedding = f"{product_name} {details} {category}"
                        
                        # Generate embedding
                        embedding = self.model.encode(text_for_embedding).tolist()
                        
                        # Categorize
                        main_category = self.categorize_product(category)
                        
                        product = {
                            'id': f"{gender}_{category}_{idx}",
                            'name': product_name,
                            'description': details,
                            'price': price,
                            'link': link,
                            'image_url': image_url,
                            'gender': gender,
                            'category': category,
                            'main_category': main_category,
                            'embedding': embedding,
                            'text': text_for_embedding
                        }
                        
                        all_products.append(product)
                        count += 1
                    
                    print(f"    ✓ Processed {count} items")
                        
                except Exception as e:
                    print(f"    ✗ Error processing {csv_file.name}: {str(e)}")
        
        # Insert all products into database
        print(f"\nInserting {len(all_products)} products into Endee database...")
        self.db.clear()  # Clear existing data
        
        # Insert in batches of 100
        batch_size = 100
        for i in range(0, len(all_products), batch_size):
            batch = all_products[i:i+batch_size]
            self.db.insert(batch)
            print(f"  Inserted {min(i+batch_size, len(all_products))}/{len(all_products)} products...")
        
        print(f"✅ Successfully loaded {len(all_products)} products into Endee!")
        return len(all_products)
    
    def get_stats(self):
        """Get database statistics"""
        return self.db.get_stats()

if __name__ == "__main__":
    print("🚀 Starting data processing...")
    processor = DataProcessor()
    
    # Process all CSV files
    count = processor.process_csv_files()
    
    # Show statistics
    stats = processor.get_stats()
    print("\n📊 Database Statistics:")
    print(f"Total products: {stats['total']}")
    print(f"\nBy Category:")
    for cat, count in stats['categories'].items():
        print(f"  {cat}: {count}")
    print(f"\nBy Gender:")
    for gender, count in stats['genders'].items():
        print(f"  {gender}: {count}")