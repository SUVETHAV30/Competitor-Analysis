import json
import sqlite3
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid


class LocalStorage:
    """Simple local storage using SQLite and JSON files"""
    
    def __init__(self, db_path: str = "brand_tree.db"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialize SQLite database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Products table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id TEXT PRIMARY KEY,
                url TEXT UNIQUE,
                title TEXT,
                brand TEXT,
                description TEXT,
                price TEXT,
                sku TEXT,
                category TEXT,
                is_product BOOLEAN,
                confidence REAL,
                data JSON,
                scraped_at TIMESTAMP,
                embedding_id TEXT
            )
        ''')
        
        # Pages table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pages (
                id TEXT PRIMARY KEY,
                url TEXT UNIQUE,
                html TEXT,
                is_product BOOLEAN,
                confidence REAL,
                scraped_at TIMESTAMP
            )
        ''')
        
        # Images table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS images (
                id TEXT PRIMARY KEY,
                product_id TEXT,
                url TEXT,
                local_path TEXT,
                features JSON,
                is_primary BOOLEAN,
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def store_page(self, url: str, html: str, is_product: bool, confidence: float) -> str:
        """Store crawled page"""
        page_id = str(uuid.uuid4())
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO pages 
            (id, url, html, is_product, confidence, scraped_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (page_id, url, html, is_product, confidence, datetime.now()))
        
        conn.commit()
        conn.close()
        
        return page_id
    
    def store_product(self, product_data: Dict[str, Any]) -> str:
        """Store extracted product data"""
        product_id = str(uuid.uuid4())
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO products 
            (id, url, title, brand, description, price, sku, category, 
             is_product, confidence, data, scraped_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            product_id,
            product_data.get('source_url'),
            product_data.get('name'),
            product_data.get('brand'),
            product_data.get('description'),
            product_data.get('price'),
            product_data.get('sku'),
            product_data.get('category'),
            True,
            product_data.get('confidence', 1.0),
            json.dumps(product_data),
            datetime.now()
        ))
        
        conn.commit()
        conn.close()
        
        return product_id
    
    def store_image(self, product_id: str, image_data: Dict[str, Any]) -> str:
        """Store image data"""
        image_id = str(uuid.uuid4())
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO images 
            (id, product_id, url, local_path, features, is_primary)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            image_id,
            product_id,
            image_data.get('url'),
            image_data.get('local_path'),
            json.dumps(image_data),
            image_data.get('is_primary', False)
        ))
        
        conn.commit()
        conn.close()
        
        return image_id
    
    def get_products(self, limit: int = None) -> List[Dict[str, Any]]:
        """Retrieve stored products"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = 'SELECT * FROM products ORDER BY scraped_at DESC'
        if limit:
            query += f' LIMIT {limit}'
        
        cursor.execute(query)
        rows = cursor.fetchall()
        
        products = []
        for row in rows:
            product = {
                'id': row[0],
                'url': row[1],
                'title': row[2],
                'brand': row[3],
                'description': row[4],
                'price': row[5],
                'sku': row[6],
                'category': row[7],
                'is_product': row[8],
                'confidence': row[9],
                'data': json.loads(row[10]) if row[10] else {},
                'scraped_at': row[11]
            }
            products.append(product)
        
        conn.close()
        return products
    
    def get_brands(self) -> List[str]:
        """Get unique brands"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT DISTINCT brand FROM products WHERE brand IS NOT NULL')
        brands = [row[0] for row in cursor.fetchall()]
        
        conn.close()
        return brands
