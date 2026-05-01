import imagehash
from PIL import Image
import os

class ItemMatcher:
    def __init__(self, threshold=10):
        # Lower threshold = stricter match (0 is identical)
        self.threshold = threshold

    def get_image_hash(self, image_path):
        """Generates a perceptual hash for an image."""
        if not os.path.exists(image_path):
            print(f"Image not found: {image_path}")
            return None
        try:
            img = Image.open(image_path)
            return imagehash.average_hash(img)
        except Exception as e:
            print(f"Error processing image {image_path}: {e}")
            return None

    def find_matches(self, user_image_path, found_items_list):
        """
        Compares user image against a list of found items.
        found_items_list: List of dictionaries/objects containing 'id' and 'image_path'
        """
        user_hash = self.get_image_hash(user_image_path)
        if user_hash is None:
            return []

        matches = []
        for item in found_items_list:
            item_hash = self.get_image_hash(item['image_path'])
            
            if item_hash:
                # Calculate the difference between hashes
                distance = user_hash - item_hash
                if distance <= self.threshold:
                    matches.append({
                        'item_id': item['id'],
                        'confidence': 100 - (distance * 2), # Simple confidence score
                        'distance': distance
                    })
        
        # Sort matches by best similarity (lowest distance)
        return sorted(matches, key=lambda x: x['distance'])

    def text_keyword_match(self, user_desc, item_desc):
        """Simple text keyword matching logic."""
        user_keywords = set(user_desc.lower().split())
        item_keywords = set(item_desc.lower().split())
        return len(user_keywords.intersection(item_keywords)) > 0
