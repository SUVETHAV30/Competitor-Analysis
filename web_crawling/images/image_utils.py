import hashlib
import requests
from PIL import Image
from io import BytesIO
from typing import Dict, Any, Optional
import imagehash
from pathlib import Path
import uuid


class ImageProcessor:
    """Process and analyze product images"""
    
    def __init__(self, storage_dir: str = "images"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
    
    def download_and_process(self, image_url: str, alt_text: str = None) -> Optional[Dict[str, Any]]:
        """Download image and extract features"""
        try:
            # Download image
            response = requests.get(image_url, stream=True, timeout=10,
                                 headers={'User-Agent': 'BrandTreeBot/1.0'})
            response.raise_for_status()
            
            if 'image' not in response.headers.get('content-type', ''):
                return None
            
            image_data = response.content
            
            # Generate unique filename
            image_hash = hashlib.md5(image_data).hexdigest()
            filename = f"{image_hash}.jpg"
            filepath = self.storage_dir / filename
            
            # Save image
            with open(filepath, 'wb') as f:
                f.write(image_data)
            
            # Process image
            features = self._extract_features(image_data, alt_text)
            features.update({
                'url': image_url,
                'local_path': str(filepath),
                'filename': filename,
                'size_bytes': len(image_data)
            })
            
            return features
            
        except Exception as e:
            print(f"Error processing image {image_url}: {e}")
            return None
    
    def _extract_features(self, image_data: bytes, alt_text: str = None) -> Dict[str, Any]:
        """Extract image features"""
        features = {}
        
        try:
            # Open image
            img = Image.open(BytesIO(image_data))
            
            # Basic properties
            features['width'], features['height'] = img.size
            features['aspect_ratio'] = features['width'] / features['height']
            features['format'] = img.format
            features['mode'] = img.mode
            
            # Perceptual hash for deduplication
            features['phash'] = str(imagehash.phash(img))
            features['dhash'] = str(imagehash.dhash(img))
            
            # Image quality heuristics
            min_dimension = min(features['width'], features['height'])
            features['is_high_quality'] = min_dimension >= 300
            features['is_square'] = abs(features['aspect_ratio'] - 1.0) < 0.1
            
            # Alt text analysis
            if alt_text:
                alt_lower = alt_text.lower()
                features['has_product_keywords'] = any(
                    keyword in alt_lower 
                    for keyword in ['product', 'item', 'buy', 'price', 'sale']
                )
            else:
                features['has_product_keywords'] = False
            
            features['alt_text'] = alt_text or ''
            
        except Exception as e:
            print(f"Error extracting image features: {e}")
            features = {'error': str(e)}
        
        return features