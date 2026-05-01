from matcher import ItemMatcher

# 1. Initialize your matcher
matcher = ItemMatcher(threshold=15) 

# 2. Simulate the database of found items
mock_database = [
    {'id': 101, 'image_path': 'Bottle2.jpg', 'name': 'Bottle2'},
    {'id': 102, 'image_path': 'Bottle3.jpg', 'name': 'Bottle3'}
]

# 3. The image the user just uploaded
user_uploaded_image = 'LostBottle.jpg'

print(f"--- Scanning for matches for: {user_uploaded_image} ---")

# 4. Run the match
results = matcher.find_matches(user_uploaded_image, mock_database)

# 5. Check the output
if results:
    for match in results:
        print(f"MATCH FOUND! Item ID: {match['item_id']}")
        print(f"Similarity Score: {match['confidence']}%")
else:
    print("No matches found in the database.")
