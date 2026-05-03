import imagehash
from PIL import Image
import os
import re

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
                distance = int(user_hash - item_hash)
                if distance <= self.threshold:
                    matches.append({
                        'item_id': item['id'],
                        'confidence': 100 - (distance * 2), # Simple confidence score
                        'distance': distance
                    })
        
        # Sort matches by best similarity (lowest distance)
        return sorted(matches, key=lambda x: x['distance'])

    def text_keyword_match(self, user_desc, item_desc, minimum_overlap=2):
        """Return True when descriptions share enough meaningful words."""
        user_keywords = self._keywords(user_desc)
        item_keywords = self._keywords(item_desc)
        return len(user_keywords.intersection(item_keywords)) >= minimum_overlap

    def score_item_match(self, source_item, candidate_item):
        """
        Compare category, description keywords, and image hashes for two item-like
        objects or dictionaries. Returns a match dict or None.
        """
        source = self._as_dict(source_item)
        candidate = self._as_dict(candidate_item)

        keyword_overlap = len(
            self._keywords(source.get("description")).intersection(
                self._keywords(candidate.get("description"))
            )
        )
        image_distance = self._image_distance(
            source.get("image_path"),
            candidate.get("image_path"),
        )

        category_matches = (
            not source.get("category")
            or not candidate.get("category")
            or source["category"] == candidate["category"]
        )
        text_matches = category_matches and keyword_overlap >= 2
        image_matches = image_distance is not None and image_distance <= self.threshold

        if not text_matches and not image_matches:
            return None

        confidence = min(100, 45 + keyword_overlap * 12)
        if image_distance is not None:
            confidence = max(confidence, 100 - image_distance * 2)
        if image_matches and not category_matches:
            confidence = max(0, confidence - 5)

        return {
            "item_id": candidate.get("id"),
            "title": candidate.get("title") or candidate.get("name") or "Untitled",
            "contact": candidate.get("contact") or "",
            "keyword_overlap": keyword_overlap,
            "image_distance": image_distance,
            "confidence": max(0, confidence),
        }

    def find_item_matches(self, source_item, candidate_items):
        matches = []
        for candidate in candidate_items:
            match = self.score_item_match(source_item, candidate)
            if match:
                matches.append(match)
        return sorted(
            matches,
            key=lambda match: (
                -(match["confidence"]),
                match["image_distance"] if match["image_distance"] is not None else 999,
            ),
        )

    def _image_distance(self, source_path, candidate_path):
        if not source_path or not candidate_path:
            return None

        source_hash = self.get_image_hash(source_path)
        candidate_hash = self.get_image_hash(candidate_path)
        if source_hash is None or candidate_hash is None:
            return None
        return int(source_hash - candidate_hash)

    def _keywords(self, text):
        stopwords = {"the", "and", "for", "with", "from", "this", "that", "item"}
        words = re.findall(r"[a-z0-9]+", (text or "").lower())
        return {word for word in words if len(word) > 2 and word not in stopwords}

    def _as_dict(self, item):
        if isinstance(item, dict):
            return item
        return {
            "id": getattr(item, "id", None),
            "title": getattr(item, "title", None),
            "name": getattr(item, "name", None),
            "description": getattr(item, "description", None),
            "category": getattr(item, "category", None),
            "contact": getattr(item, "contact", None),
            "image_path": getattr(item, "image_path", None),
        }
